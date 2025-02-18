const express = require('express')
const fs = require('fs')
const path = require('path')
const Papa = require('papaparse')
const cors = require("cors")

const app = express()
const port = 3001

app.use(cors())

app.use(express.json())

const csvFilePath = path.join(__dirname, 'all_paths.csv')

app.get('/csv-data', (req, res) => {
    fs.readFile(csvFilePath, 'utf8', (err, data) => {
        if (err) {
            return res.status(500).json({ message: 'Error reading CSV file' })
        }

        Papa.parse(data, {
            header: false,
            dynamicTyping: true,
            complete: (result) => {
                res.json(result.data)
            },
        })
    })
})

app.post('/write-csv', (req, res) => {
    const newData = req.body

    const csv = Papa.unparse(newData)

    fs.writeFile(csvFilePath, csv, 'utf8', (err) => {
        if (err) {
            return res.status(500).json({ message: 'Error writing CSV file' })
        }

        res.json({ message: 'CSV file successfully updated' })
    })
})

app.listen(port, () => {
    console.log(`Server is running on http://localhost:${port}`)
})
