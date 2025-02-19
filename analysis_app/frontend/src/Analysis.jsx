import { useState, useEffect } from "react"
import axios from 'axios'


const Analysis = () => {

  const [csvData, setCsvData] = useState([])
  const [currentPathIndex, setCurrentPathIndex] = useState(0)
  const [currentIndex, setCurrentIndex] = useState(1)
  const [dataLen, setDataLen] = useState(0)


  const handleComparison = () => {
    setDataLen(prev => prev - 1)
    const articleCount = csvData[currentPathIndex].length - 2
    if (currentIndex < articleCount) {
      setCurrentIndex(prev => prev + 1)
      return
    }
    setCurrentPathIndex(prev => prev + 1)
  }

  useEffect(() => {
    axios({
      url: 'http://localhost:3001/csv-data',
      method: "GET",
    })
      .then((res) => {
        if (res.data && csvData.length === 0) {
          setCsvData(res.data)
        }
      })
      .catch((err) => console.log("Error: ", err))
  }, [])

  useEffect(() => {
    const totalDataPoints = csvData.reduce((acc, path) => {
      // when we encounter the last item in the list
      if (!path[0]) {
        return acc
      }
      let len = 0
      path.forEach(article => article ? len++ : null)
      return acc + len - 2
    }, 0)

    setDataLen(totalDataPoints)
  }, [csvData])


  const startArticle = csvData[currentPathIndex]?.[0] ?? 'error!'
  const currentArticle = csvData[currentPathIndex]?.[currentIndex] ?? 'error!'
  const endArticle = csvData[currentPathIndex]?.[csvData[currentPathIndex].length - 1] ?? 'error!'

  return (
    <div className="flex-row justify-center items-center my-16 w-full h-64 bg-gray border-3 border-x-0">
      <div className="font-bold text-lg">Articles left: {dataLen}</div>
      <div className="flex justify-center items-center h-full gap-20">
        <button onClick={handleComparison} className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">{startArticle}</button>
        <button className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg">{currentArticle}</button>
        <button onClick={handleComparison} className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">{endArticle}</button>
      </div>
    </div>
  )
}

export default Analysis
