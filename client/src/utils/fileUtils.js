// File upload utilities

const CHUNK_SIZE = 1024 * 1024; // 1MB chunks

export const splitFileIntoChunks = (file) => {
  const chunks = [];
  let offset = 0;

  while (offset < file.size) {
    const chunk = file.slice(offset, offset + CHUNK_SIZE);
    chunks.push(chunk);
    offset += CHUNK_SIZE;
  }

  return chunks;
};

export const uploadChunkToNode = async (url, chunk) => {
  const response = await fetch(url, {
    method: 'PUT',
    body: chunk,
    headers: {
      'Content-Type': 'application/octet-stream',
    },
  });

  if (!response.ok) {
    throw new Error(`Failed to upload chunk to ${url}`);
  }

  return response;
};

export const downloadChunkFromNode = async (url) => {
  const response = await fetch(url);
  
  if (!response.ok) {
    throw new Error(`Failed to download chunk from ${url}`);
  }

  return await response.blob();
};

export const assembleChunks = (chunks) => {
  return new Blob(chunks);
};

export const downloadBlob = (blob, filename) => {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};

export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
};
