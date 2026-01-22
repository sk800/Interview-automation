import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Webcam from 'react-webcam'
import axios from 'axios'
import RecordRTC from 'recordrtc'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface Question {
  id: number
  question_text: string
  question_type: string
}

interface Answer {
  id: number
  score: number
  feedback: string
}

const Interview = () => {
  const { interviewId } = useParams<{ interviewId: string }>()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState<Question[]>([])
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [scores, setScores] = useState<{ [key: number]: Answer }>({})
  const [isRecording, setIsRecording] = useState(false)
  const [isVideoOn, setIsVideoOn] = useState(true)
  
  const webcamRef = useRef<Webcam>(null)
  const recorderRef = useRef<RecordRTC | null>(null)
  const mediaStreamRef = useRef<MediaStream | null>(null)
  const videoIntervalRef = useRef<NodeJS.Timeout | null>(null)

  useEffect(() => {
    fetchQuestions()
    startVideoMonitoring()
    return () => {
      stopVideoMonitoring()
      if (recorderRef.current) {
        recorderRef.current.destroy()
      }
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop())
      }
    }
  }, [interviewId])

  const fetchQuestions = async () => {
    try {
      const response = await axios.get(`${API_URL}/interview/${interviewId}/questions`)
      setQuestions(response.data)
    } catch (error) {
      console.error('Error fetching questions:', error)
    }
  }

  const startVideoMonitoring = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true
      })
      mediaStreamRef.current = stream
      setIsVideoOn(true)

      // Capture video frames periodically for monitoring
      videoIntervalRef.current = setInterval(async () => {
        if (webcamRef.current && webcamRef.current.video) {
          const video = webcamRef.current.video
          if (video.readyState === video.HAVE_ENOUGH_DATA) {
            // Video monitoring happens in background
            // In production, send frames to backend for face verification
          }
        }
      }, 5000) // Every 5 seconds
    } catch (error) {
      console.error('Error accessing camera:', error)
    }
  }

  const stopVideoMonitoring = () => {
    if (videoIntervalRef.current) {
      clearInterval(videoIntervalRef.current)
    }
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop())
    }
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
        video: false
      })
      
      recorderRef.current = new RecordRTC(stream, {
        type: 'audio',
        mimeType: 'audio/webm'
      })
      
      recorderRef.current.startRecording()
      setIsRecording(true)
    } catch (error) {
      console.error('Error starting recording:', error)
    }
  }

  const stopRecording = (): Promise<Blob> => {
    return new Promise((resolve) => {
      if (recorderRef.current) {
        recorderRef.current.stopRecording(() => {
          const blob = recorderRef.current?.getBlob()
          setIsRecording(false)
          if (blob) {
            resolve(blob)
          }
        })
      }
    })
  }

  const handleSubmitAnswer = async () => {
    if (!answer.trim() && !isRecording) {
      alert('Please provide an answer or record audio')
      return
    }

    setSubmitting(true)
    const currentQuestion = questions[currentQuestionIndex]

    try {
      const formData = new FormData()
      formData.append('question_id', currentQuestion.id.toString())

      if (answer.trim()) {
        formData.append('answer_text', answer)
      }

      // Handle audio recording
      if (isRecording) {
        const audioBlob = await stopRecording()
        formData.append('audio_file', audioBlob, 'audio.webm')
      }

      // Capture video frame for verification
      if (webcamRef.current && webcamRef.current.video) {
        const video = webcamRef.current.video
        if (video.readyState === video.HAVE_ENOUGH_DATA) {
          const canvas = document.createElement('canvas')
          canvas.width = video.videoWidth
          canvas.height = video.videoHeight
          const ctx = canvas.getContext('2d')
          if (ctx) {
            ctx.drawImage(video, 0, 0)
            const blob = await new Promise<Blob | null>((resolve) => {
              canvas.toBlob((b) => resolve(b), 'image/jpeg', 0.95)
            })
            if (blob) {
              formData.append('video_file', blob, 'frame.jpg')
            }
          }
        }
      }

      const response = await axios.post(
        `${API_URL}/interview/${interviewId}/answer`,
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      )

      setScores({ ...scores, [currentQuestion.id]: response.data })
      setAnswer('')

      if (currentQuestionIndex < questions.length - 1) {
        setCurrentQuestionIndex(currentQuestionIndex + 1)
      } else {
        // Complete interview
        await completeInterview()
      }
    } catch (error) {
      console.error('Error submitting answer:', error)
      alert('Failed to submit answer. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const completeInterview = async () => {
    try {
      await axios.post(`${API_URL}/interview/${interviewId}/complete`)
      alert('Interview completed! Report has been sent to HR.')
      navigate('/login')
    } catch (error) {
      console.error('Error completing interview:', error)
    }
  }

  const toggleVideo = () => {
    if (mediaStreamRef.current) {
      const videoTrack = mediaStreamRef.current.getVideoTracks()[0]
      if (videoTrack) {
        videoTrack.enabled = !isVideoOn
        setIsVideoOn(!isVideoOn)
      }
    }
  }

  if (questions.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  const currentQuestion = questions[currentQuestionIndex]
  const progress = ((currentQuestionIndex + 1) / questions.length) * 100
  const currentScore = scores[currentQuestion.id]

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-primary-100 py-8 px-4">
      <div className="max-w-6xl mx-auto">
        {/* Progress Bar */}
        <div className="bg-white rounded-lg shadow-md p-4 mb-6">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
            <span className="text-sm font-medium text-primary-600">
              {Math.round(progress)}% Complete
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-primary-600 to-primary-700 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Video Section */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="text-lg font-semibold mb-4 text-gray-800">Video Monitoring</h3>
              <div className="relative bg-black rounded-lg overflow-hidden" style={{ aspectRatio: '4/3' }}>
                {isVideoOn ? (
                  <Webcam
                    ref={webcamRef}
                    audio={false}
                    videoConstraints={{ facingMode: 'user' }}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center bg-gray-800">
                    <svg className="w-16 h-16 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                  </div>
                )}
              </div>
              <div className="mt-4 flex gap-2">
                <button
                  onClick={toggleVideo}
                  className={`flex-1 py-2 px-4 rounded-lg font-medium transition ${
                    isVideoOn
                      ? 'bg-red-500 text-white hover:bg-red-600'
                      : 'bg-green-500 text-white hover:bg-green-600'
                  }`}
                >
                  {isVideoOn ? 'Turn Off' : 'Turn On'}
                </button>
              </div>
              {currentScore && (
                <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg">
                  <p className="text-sm font-medium text-green-800">
                    Score: {currentScore.score}/10
                  </p>
                  <p className="text-xs text-green-700 mt-1">{currentScore.feedback}</p>
                </div>
              )}
            </div>
          </div>

          {/* Question and Answer Section */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">
                  {currentQuestion.question_text}
                </h2>
                <span className="inline-block px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm font-medium">
                  {currentQuestion.question_type}
                </span>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Your Answer
                  </label>
                  <textarea
                    value={answer}
                    onChange={(e) => setAnswer(e.target.value)}
                    rows={8}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition"
                    placeholder="Type your answer here or use the audio recording feature..."
                  />
                </div>

                <div className="flex gap-4">
                  <button
                    onClick={isRecording ? stopRecording : startRecording}
                    className={`flex-1 py-3 px-4 rounded-lg font-semibold transition ${
                      isRecording
                        ? 'bg-red-500 text-white hover:bg-red-600'
                        : 'bg-blue-500 text-white hover:bg-blue-600'
                    }`}
                  >
                    {isRecording ? (
                      <span className="flex items-center justify-center gap-2">
                        <span className="w-3 h-3 bg-white rounded-full animate-pulse"></span>
                        Stop Recording
                      </span>
                    ) : (
                      'Record Audio Answer'
                    )}
                  </button>

                  <button
                    onClick={handleSubmitAnswer}
                    disabled={submitting || (!answer.trim() && !isRecording)}
                    className="flex-1 bg-gradient-to-r from-primary-600 to-primary-700 text-white py-3 px-4 rounded-lg font-semibold hover:from-primary-700 hover:to-primary-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition"
                  >
                    {submitting ? 'Submitting...' : currentQuestionIndex < questions.length - 1 ? 'Next Question' : 'Complete Interview'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Interview

