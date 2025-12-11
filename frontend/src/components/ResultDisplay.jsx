import React from 'react';

const ResultDisplay = ({ result }) => {
  if (!result) return null;

  const isVideo = result.frames && Array.isArray(result.frames);

  return (
    <div className="bg-white mt-6 p-6 rounded shadow w-full max-w-2xl">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">
        {isVideo ? '🎞️ Video Analysis Result' : '🖼️ Image Analysis Result'}
      </h2>

      {isVideo ? (
        <>
          <div className="result-summary">
            <p><strong>Total Frames:</strong> {result.summary.total_frames}</p>
            <p><strong>AI Frames:</strong> {result.summary.ai_frames}</p>
            <p><strong>AI Ratio:</strong> {(result.summary.ai_ratio * 100).toFixed(2)}%</p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-h-96 overflow-y-auto">
            {result.frames.map((frame, index) => (
              <div
                key={index}
                className={`result-frame ${frame.prediction === 'AI-generated' ? 'ai-generated' : 'real'}`}
              >
                <p className="text-sm font-semibold">Frame {frame.frame}</p>
                <p className="text-xs">
                  Prediction: <strong>{frame.prediction}</strong>
                </p>
                <p className="text-xs">Confidence: {(frame.confidence * 100).toFixed(1)}%</p>

                {frame.heatmap_url && (
                  <img
                    src={frame.heatmap_url}
                    alt={`Frame ${frame.frame} heatmap`}
                    className="heatmap-image mt-2"
                  />
                )}
              </div>
            ))}
          </div>
        </>
      ) : (
        <>
          <div className="result-summary">
            <p><strong>Prediction:</strong> {result.prediction}</p>
            <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(2)}%</p>
          </div>

          {result.heatmap && (
            <div className="mt-4">
              <p className="text-sm text-gray-500 mb-2">Heatmap:</p>
              <img
  src={`${result.heatmap}?t=${Date.now()}`} // 👈 this appends a timestamp to force refresh
  alt="Heatmap"
  className="w-full max-w-md rounded border"
/>

            </div>
          )}

          {result.metadata && (
            <div className="mt-4 text-sm text-gray-700">
              <p><strong>Metadata:</strong></p>
              <pre className="bg-gray-100 p-2 rounded text-xs overflow-x-auto">
                {JSON.stringify(result.metadata, null, 2)}
              </pre>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default ResultDisplay;
