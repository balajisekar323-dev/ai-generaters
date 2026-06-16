import React from 'react'

export default function UploadBox({ onFile, onSubmit, file }) {
	const handleChange = (e) => {
		const f = e.target.files && e.target.files[0]
		if (f) onFile(f)
	}

	return (
		<div className="upload-box">
			<label className="upload-label">
				<input type="file" accept="video/*" onChange={handleChange} />
				<div className="upload-instructions">
					{file ? (
						<div>
							<strong>Selected:</strong> {file.name} ({Math.round(file.size / 1024)} KB)
						</div>
					) : (
						<div>Click to select a video file or drag it here</div>
					)}
				</div>
			</label>

			<div className="upload-actions">
				<button onClick={onSubmit} className="btn primary">
					Generate Captions & Hooks
				</button>
			</div>
		</div>
	)
}
