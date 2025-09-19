import React, {useState} from 'react'
import axios from 'axios'
import FaultCard from './FaultCard'
import Sidebar from './Sidebar'
import TroubleshootPanel from './TroubleshootPanel'

export default function Dashboard(){
  const [reports, setReports] = useState([])
  const [selected, setSelected] = useState(null)

  async function runQuery(q){
    try{
      const res = await axios.post('http://localhost:8000/diagnose',{query:q})
      setReports([res.data])
    }catch(e){
      alert('Error contacting backend: ' + e.message)
    }
  }

  return (
    <div className="flex gap-4 p-4">
      <Sidebar onQuery={runQuery} />
      <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="md:col-span-2">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {reports.length===0? (
              <div className="col-span-full p-8 bg-white rounded shadow">No reports yet. Run a diagnosis.</div>
            ) : reports.map((r, i)=> <FaultCard key={i} data={r} onOpen={()=>setSelected(r)} />)}
          </div>
        </div>
        <div className="md:col-span-1">
          <TroubleshootPanel report={selected} />
        </div>
      </div>
    </div>
  )
}
