import React, { useState } from 'react'; // ✅ this line is needed
import UploadForm from './components/UploadForm';
import ResultDisplay from './components/ResultDisplay';
const App = () => {
  const [result, setResult] = useState(null);

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center justify-center p-6">
      <UploadForm onUploadComplete={setResult} />
      {result && <ResultDisplay result={result} />}
    </div>
  );
};

export default App;
