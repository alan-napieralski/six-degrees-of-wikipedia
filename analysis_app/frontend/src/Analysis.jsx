import { useState, useEffect } from "react"
import axios from 'axios'


const Analysis = () => {

  const [csvData, setCsvData] = useState([])
  const [current, setCurrent] = useState('')
  const [dataLen, setDataLen] = useState(0)


  const handleComparison = () => {

  }

  useEffect(() => {
    axios({
      url: 'http://localhost:3001/csv-data',
      method: "GET",
    })
      .then((res) => {
        // TODO: figure out the way you want to analyse the data
        if (res.data && csvData.length === 0) {
          res.data.reduce((acc, prev) => {
            prev.map(article => )
          })
          setCsvData(res.data)
        }
      })
      .catch((err) => console.log("Error: ", err))
  }, [])

  useEffect(() => {
    const totalDataPoints = csvData.reduce((acc, prev) => {
      if (prev === null) {
        return acc
      }

      return prev.length + acc
    }, 0)

    setDataLen(totalDataPoints)
  }, [csvData])

  return (
    <div className="flex-row justify-center items-center my-16 w-full h-64 bg-gray border-3 border-x-0">
      <div className="font-bold text-lg">Articles left: {dataLen}</div>
      <div className="flex justify-center items-center h-full gap-20">
        <button className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">Start</button>
        <button className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg">{current}</button>
        <button className="flex justify-center items-center font-bold text-lg min-w-32 max-w-60 h-20 border-3 rounded-lg hover:bg-green-200">End</button>
      </div>
    </div>
  )
}

export default Analysis
