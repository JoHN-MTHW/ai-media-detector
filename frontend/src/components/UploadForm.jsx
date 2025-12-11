import React, { useState } from 'react';
import axios from 'axios';

const UploadForm = ({ onUploadComplete }) => {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [uploading, setUploading] = useState(false);
  const [fileType, setFileType] = useState(''); // "image" or "video"

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    setFile(selectedFile);

    if (!selectedFile) return;

    const type = selectedFile.type.startsWith('video') ? 'video' : 'image';
    setFileType(type);
    setPreviewUrl(URL.createObjectURL(selectedFile));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!file) return;

    // File size validation
    const MAX_VIDEO_SIZE = 50 * 1024 * 1024; // 50MB
    const MAX_IMAGE_SIZE = 10 * 1024 * 1024; // 10MB

    if (fileType === 'video' && file.size > MAX_VIDEO_SIZE) {
      alert('Video file is too large. Maximum size is 50MB.');
      return;
    }

    if (fileType === 'image' && file.size > MAX_IMAGE_SIZE) {
      alert('Image file is too large. Maximum size is 10MB.');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const endpoint =
        fileType === 'video'
          ? 'http://localhost:8000/analyze/video/'
          : 'http://localhost:8000/analyze/image/';

      const response = await axios.post(endpoint, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      onUploadComplete(response.data);
    } catch (error) {
      alert('Error uploading file');
      console.error(error);
    } finally {
      setUploading(false);
    }
  };

  const reset = () => {
    setFile(null);
    setPreviewUrl('');
    setFileType('');
    onUploadComplete(null);
  };

  return (
    <div className="bg-white shadow p-6 rounded w-full max-w-md">
      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="file"
          accept="image/*,video/*"
          onChange={handleFileChange}
          className="block w-full text-sm text-gray-500"
        />
        {previewUrl && (
          <div className="mt-4">
            {fileType === 'image' ? (
              <img src={previewUrl} alt="preview" className="rounded shadow w-full" />
            ) : (
              <video controls src={previewUrl} className="rounded shadow w-full" />
            )}
          </div>
        )}

        <div className="flex gap-4">
          <button
            type="submit"
            className="bg-blue-500 text-white px-4 py-2 rounded"
            disabled={uploading}
          >
            {uploading ? 'Uploading...' : 'Upload'}
          </button>
          <button
            type="button"
            onClick={reset}
            className="bg-gray-400 text-white px-4 py-2 rounded"
          >
            Reset
          </button>
        </div>
      </form>
    </div>
  );
};

export default UploadForm;
