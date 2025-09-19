import React from 'react'

export default function TroubleshootPanel({report}){
  if(!report) return <div className="p-4 bg-white rounded shadow">Select a report</div>
  return (
    <div className="p-4 bg-white rounded shadow max-h-[80vh] overflow-auto">
      <h3 className="font-bold">Detailed Troubleshooting</h3>
      <pre className="text-sm">{JSON.stringify(report, null, 2)}</pre>
    </div>
  )
}
