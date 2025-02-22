import { useEffect, useState, useCallback } from 'react'
import wiki from 'wtf_wikipedia'


const Categories = ({ articleInfo }) => {
  const [focus, setFocus] = useState(1)
  const [categories, setCategories] = useState([])
  const [isLoading, setIsLoading] = useState(false)

  const getCategories = async (title) => {
    let doc = await wiki.fetch(title)
    console.log(doc.categories())
    return doc.categories()
  }

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setIsLoading(true)
        setCategories([])
        if (articleInfo) {
          const res = await getCategories(articleInfo[focus])
          setCategories(res)
        }
      } catch (error) {
        setCategories([])
        console.error("Error fetching categories:", error)
      } finally {
        setIsLoading(false)
      }
    }

    fetchCategories()
  }, [focus, articleInfo])

  const categoriesList = useCallback(() => {
    return categories.map((category, index) => {
      return (
        <div key={index} className="break-words overflow-hidden border-3 rounded-lg m-3 p-2 font-semibold">
          {category}
        </div>
      )
    })
  }, [categories, isLoading])

  return (
    <div className="flex-row">
      <div className="font-bold mb-4 text-2xl">Categories: </div>
      <div className='grid grid-cols-3'>
        <button onClick={() => setFocus(0)} className={`text-xl font-bold border-3 ${focus === 0 ? 'bg-green-100' : 'bg-gray-100'} hover:bg-green-100`}>Start</button>
        <button onClick={() => setFocus(1)} className={`text-xl font-bold border-3 ${focus === 1 ? 'bg-green-100' : 'bg-gray-100'} hover:bg-green-100`}>Current</button>
        <button onClick={() => setFocus(2)} className={`text-xl font-bold border-3 ${focus === 2 ? 'bg-green-100' : 'bg-gray-100'} hover:bg-green-100`}>End</button>
      </div>
      <div className="grid grid-cols-8 p-4">
        {categoriesList()}
      </div>
    </div>
  )
}

export default Categories
