import { useState, useEffect } from 'react';
import { Download, Trash2, RefreshCw } from 'lucide-react';
import { listFiles, deleteFile, getDownloadInfo } from '../api/client';
import { downloadChunkFromNode, assembleChunks, downloadBlob } from '../utils/fileUtils';

function FileList({ refreshTrigger }) {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(null);
  const [downloadProgress, setDownloadProgress] = useState(0);

  const loadFiles = async () => {
    setLoading(true);
    try {
      const data = await listFiles();
      setFiles(data.files || []);
    } catch (error) {
      console.error('Failed to load files:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFiles();
  }, [refreshTrigger]);

  const handleDownload = async (fileId, filename) => {
    setDownloading(fileId);
    setDownloadProgress(0);

    try {
      const downloadInfo = await getDownloadInfo(fileId);
      const urls = downloadInfo.download_urls;
      const chunks = [];

      for (let i = 0; i < urls.length; i++) {
        const chunk = await downloadChunkFromNode(urls[i]);
        chunks.push(chunk);
        setDownloadProgress(((i + 1) / urls.length) * 100);
      }

      const file = assembleChunks(chunks);
      downloadBlob(file, filename);

    } catch (error) {
      alert(`Download failed: ${error.message}`);
      console.error('Download error:', error);
    } finally {
      setDownloading(null);
      setDownloadProgress(0);
    }
  };

  const handleDelete = async (fileId, filename) => {
    if (!confirm(`Delete ${filename}?`)) return;

    try {
      await deleteFile(fileId);
      loadFiles();
    } catch (error) {
      alert(`Delete failed: ${error.message}`);
      console.error('Delete error:', error);
    }
  };

  const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleString();
  };

  if (loading) {
    return (
      <div className="card">
        <h2>My Files</h2>
        <div className="loading">Loading files...</div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <h2>My Files</h2>
        <button onClick={loadFiles} className="btn btn-icon" title="Refresh">
          <RefreshCw size={18} />
        </button>
      </div>

      {files.length === 0 ? (
        <div className="empty-state">No files yet. Upload one to get started!</div>
      ) : (
        <div className="file-list">
          {files.map((file) => (
            <div key={file.file_id} className="file-item">
              <div className="file-info">
                <div className="file-name">{file.filename}</div>
                <div className="file-meta">
                  {file.num_chunks} chunks • {file.status} • {formatDate(file.upload_time)}
                </div>
              </div>

              <div className="file-actions">
                {downloading === file.file_id ? (
                  <div className="download-progress">
                    <div className="progress-mini">
                      <div 
                        className="progress-fill" 
                        style={{ width: `${downloadProgress}%` }}
                      />
                    </div>
                    <span>{Math.round(downloadProgress)}%</span>
                  </div>
                ) : (
                  <>
                    <button
                      onClick={() => handleDownload(file.file_id, file.filename)}
                      className="btn btn-icon"
                      title="Download"
                      disabled={file.status !== 'UPLOADED'}
                    >
                      <Download size={18} />
                    </button>
                    <button
                      onClick={() => handleDelete(file.file_id, file.filename)}
                      className="btn btn-icon btn-danger"
                      title="Delete"
                    >
                      <Trash2 size={18} />
                    </button>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default FileList;
