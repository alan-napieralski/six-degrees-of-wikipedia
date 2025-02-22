import { useState, useEffect } from "react"
import axios from 'axios'


const Analysis = () => {

  const [data, setData] = useState([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [isFinished, setIsFinished] = useState(false)
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  const handleComparison = (sway) => () => {
    if (!data[currentIndex].article)
      return

    setData(prevData => {
      const newData = [...prevData]
      newData[currentIndex] = { ...newData[currentIndex], val: sway }
      return newData
    })

    if ((currentIndex < data.length - 1) && !data[currentIndex].val) {
      goForwards()
    }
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
          setData(formatData(res.data))
        }
      })
      .catch((err) => console.log("Error: ", err))
  }, [])


  useEffect(() => {
    const handleKeyPress = (event) => {
      if (event.key === "ArrowLeft") {
        handleComparison(0)
      } else if (event.keu === "ArrowRight") {
        handleComparison(1)
      }
    }
  }, [])

  const articlesLeft = data.reduce((acc, prev) => prev.val === null ? ++acc : acc
    , 0)

  useEffect(() => {
    if (articlesLeft === 0 && isMounted) {
      setIsFinished(true)
    }
  }, [articlesLeft])

  const startArticle = (!isFinished ? data[currentIndex]?.start_art : 'Finished')
    || 'error!'

  const current = (!isFinished ? data[currentIndex]?.article : 'Finished')
    || 'error!'

  const endArticle = (!isFinished ? data[currentIndex]?.end_art : 'Finished')
    || 'error!'

  const currentValue = data[currentIndex]?.val
  console.log(articlesLeft)

  return (
    <div className="flex">
      <div className="flex-row justify-center items-center my-16 w-full h-64 border-3 border-x-0">
        <div className="grid grid-cols-3">
          <button onClick={goBack} className="font-bold text-lg bg-gray-300 rounded-lg">Go Back</button>
          <div className="font-bold text-lg">Articles left: {articlesLeft}</div>
          <button onClick={goForwards} className="font-bold text-lg bg-gray-300 rounded-lg">Go Forwards</button>
        </div>
        <div className={`${currentValue === null ? '' : 'bg-green-100'} grid grid-cols-3 place-items-center py-20`}>
          <button onClick={handleComparison(0)} className={`${isFinished ? 'bg-green-200' : 'bg-gray-300'} flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200`}>{startArticle}</button>
          <button className={`${isFinished ? 'bg-green-200' : ''} flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg`}>{current}</button>
          <button onClick={handleComparison(1)} className={`${isFinished ? 'bg-green-200' : ''} flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200`}>{endArticle}</button>

        </div>
      </div>


    </div>
  )
}

export default Analysis
