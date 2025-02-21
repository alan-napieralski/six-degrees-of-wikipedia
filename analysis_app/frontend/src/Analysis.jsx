import { useState, useEffect } from "react"
import axios from 'axios'


const Analysis = () => {

  const [data, setData] = useState([])
  const [currentIndex, setCurrentIndex] = useState(0)

  const handleComparison = () => {

  }

  const goForwards = () => {
    if (currentIndex + 1 >= data.length) {
      return
    }
    setCurrentIndex(prev => prev + 1)
  }

  const goBack = () => {
    if (currentIndex - 1 < 0) {
      return
    }
    setCurrentIndex(prev => prev - 1)
  }

  const formatData = (data) => {
    return data.reduce((acc, path) => {
      path.forEach((article, index) => {
        if (index === 0 || index === path.length - 1)
          return

        acc.push({
          article,
          start_art: path[0],
          end_art: path[path.length - 1],
          val: null
        })
      })

      return acc
    }, [])
  }

  useEffect(() => {
    axios({
      url: 'http://localhost:3001/csv-data',
      method: "GET",
    })
      .then((res) => {
        if (res.data && data.length === 0) {
          console.log(res.data)
          setData(formatData(res.data))
        }
      })
      .catch((err) => console.log("Error: ", err))
  }, [])


  useEffect(() => {
    const handleKeyPress = (event) => {
      if (event.key === "ArrowLeft") {
        handleComparison()
      } else if (event.keu === "ArrowRight") {
        handleComparison()
      }
    }
  }, [])

  const startArticle = data[currentIndex]?.start_art || 'error!'
  const current = data[currentIndex]?.article || 'error!'
  const endArticle = data[currentIndex]?.end_art || 'error!'


  return (
    <div className="flex">
      <div className="flex-row justify-center items-center my-16 w-full h-64 border-3 border-x-0">
        <div className="grid grid-cols-3">
          <button onClick={goBack} className="font-bold text-lg bg-gray-300 rounded-lg">Go Back</button>
          <div className="font-bold text-lg"></div>
          <button onClick={goForwards} className="font-bold text-lg bg-gray-300 rounded-lg">Go Forwards</button>
        </div>
        <div className="grid grid-cols-3 place-items-center my-20">
          <button onClick={handleComparison} className="bg-gray-300 flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">{startArticle}</button>
          <button className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg">{current}</button>
          <button onClick={handleComparison} className="bg-gray-300 flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">{endArticle}</button>

        </div>
      </div>


    </div>
  )
}

export default Analysis
