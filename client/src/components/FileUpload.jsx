import { useState } from 'react';
import { Upload } from 'lucide-react';
import { initUpload, completeUpload } from '../api/client';
import { splitFileIntoChunks, uploadChunkToNode, formatFileSize } from '../utils/fileUtils';

function FileUpload({ onUploadComplete }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState('');

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setProgress(0);
      setStatus('');
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setUploading(true);
    setStatus('Preparing upload...');
    setProgress(0);

    try {
      const chunks = splitFileIntoChunks(selectedFile);
      
      setStatus('Getting upload plan...');
      const uploadData = await initUpload(selectedFile.name, chunks.length);
      
      setStatus('Uploading chunks...');
      const uploadPlan = uploadData.upload_plan;
      const chunkIds = Object.keys(uploadPlan);
      
      for (let i = 0; i < chunks.length; i++) {
        const chunkId = chunkIds[i];
        const urls = uploadPlan[chunkId];
        
        // Upload to all replica locations
        await Promise.all(
          urls.map(url => uploadChunkToNode(url, chunks[i]))
        );
        
        setProgress(((i + 1) / chunks.length) * 100);
      }
      
      setStatus('Finalizing...');
      await completeUpload(uploadData.file_id);
      
      setStatus('Upload complete!');
      setProgress(100);
      setSelectedFile(null);
      
      if (onUploadComplete) onUploadComplete();
      
      setTimeout(() => {
        setStatus('');
        setProgress(0);
      }, 2000);
      
    } catch (error) {
      setStatus(`Error: ${error.message}`);
      console.error('Upload failed:', error);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="card">
      <h2>Upload File</h2>
      
      <div className="upload-area">
        <input
          type="file"
          onChange={handleFileSelect}
          disabled={uploading}
          id="file-input"
          style={{ display: 'none' }}
        />
        
        <label htmlFor="file-input" className="upload-label">
          <Upload size={32} />
          <span>{selectedFile ? selectedFile.name : 'Choose a file'}</span>
          {selectedFile && (
            <span className="file-size">{formatFileSize(selectedFile.size)}</span>
          )}
        </label>
      </div>

      {selectedFile && !uploading && (
        <button onClick={handleUpload} className="btn btn-primary">
          Upload
        </button>
      )}

      {uploading && (
        <div className="progress-section">
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="progress-text">{Math.round(progress)}%</div>
        </div>
      )}

      {status && <div className="status-message">{status}</div>}
    </div>
  );
}

export default FileUpload;
