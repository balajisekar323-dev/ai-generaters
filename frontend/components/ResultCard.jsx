import React from 'react'

function renderValue(val) {
	if (typeof val === 'string') return <p>{val}</p>
	if (Array.isArray(val))
		return (
			<ul>
				{val.map((v, i) => (
					<li key={i}>{v}</li>
				))}
			</ul>
		)
	if (typeof val === 'object')
		return (
			<div className="object-block">
				{Object.entries(val).map(([k, v]) => (
					<div key={k} className="kv">
						<strong>{k}:</strong> {renderValue(v)}
					</div>
				))}
			</div>
		)
	return <pre>{String(val)}</pre>
}

export default function ResultCard({ data }) {
	return (
		<div className="result-card">
			{renderValue(data)}
		</div>
	)
}
