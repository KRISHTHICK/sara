import React from 'react'

export default function FaultCard({data, onOpen}){
  const a = data.diagnosis
  return (
    <div onClick={onOpen} className="p-4 bg-white rounded-lg shadow hover:shadow-lg transform hover:-translate-y-1 transition-all cursor-pointer">
      <h3 className="font-semibold">Diagnosis</h3>
      <pre className="text-sm max-h-36 overflow-auto">{JSON.stringify(a, null, 2)}</pre>
    </div>
  )
}
