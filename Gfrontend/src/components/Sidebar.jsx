import React, {useState} from 'react'

export default function Sidebar({onQuery}){
  const [q, setQ] = useState('')
  return (
    <div className="w-72 bg-white rounded p-4 shadow flex flex-col gap-4">
      <h2 className="text-lg font-bold">Controls</h2>
      <textarea className="h-32 p-2 border rounded" value={q} onChange={e=>setQ(e.target.value)} />
      <button onClick={()=>onQuery(q)} className="py-2 rounded bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:opacity-90">Run Diagnosis</button>
      <div className="text-sm text-gray-500">Upload logs using backend endpoint /upload-log</div>
    </div>
  )
}
