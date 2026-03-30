import React from 'react';
import { Terminal, Download, AlertCircle, Code2 } from 'lucide-react';

export default function Page() {
  return (
    <div className="min-h-screen bg-[#0e1117] text-gray-100 p-8 font-sans">
      <div className="max-w-4xl mx-auto space-y-8">
        
        {/* Header */}
        <div className="border-b border-gray-800 pb-8">
          <div className="flex items-center gap-3 mb-4">
            <Terminal className="w-8 h-8 text-green-500" />
            <h1 className="text-3xl font-bold text-gray-100">GeoSentinel Python Project</h1>
          </div>
          <p className="text-xl text-gray-400">
            Your Streamlit & Python trading bot has been successfully generated in the codebase!
          </p>
        </div>

        {/* Alert Box */}
        <div className="bg-blue-900/20 border border-blue-800 rounded-lg p-6 flex gap-4">
          <AlertCircle className="w-6 h-6 text-blue-400 flex-shrink-0 mt-1" />
          <div>
            <h3 className="text-lg font-semibold text-blue-400 mb-2">Why am I seeing this page?</h3>
            <p className="text-gray-300 leading-relaxed">
              This live preview environment is built to run <strong>Next.js (React/TypeScript)</strong> web applications. It does not have a Python runtime to execute Streamlit apps. 
              <br /><br />
              The 404 error occurred because there was no Next.js homepage (<code>app/page.tsx</code>) to display. I have created this page so you can see the status of your project.
            </p>
          </div>
        </div>

        {/* Instructions */}
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-semibold text-green-500 mb-6 flex items-center gap-2">
            <Code2 className="w-5 h-5" />
            How to run your Python Bot locally
          </h2>
          
          <div className="space-y-6">
            <div className="flex gap-4">
              <div className="w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center font-bold text-green-500 flex-shrink-0">1</div>
              <div>
                <h4 className="font-medium text-gray-200 text-lg">Export the Code</h4>
                <p className="text-gray-400 mt-1">Click the <strong>Export</strong> or <strong>Share</strong> button in the top right corner of AI Studio to download the project as a ZIP file or export it to GitHub.</p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center font-bold text-green-500 flex-shrink-0">2</div>
              <div>
                <h4 className="font-medium text-gray-200 text-lg">Install Dependencies</h4>
                <p className="text-gray-400 mt-1">Extract the ZIP, open your terminal in the <code>geosentinel_trader</code> folder, and run:</p>
                <code className="block bg-black border border-gray-800 rounded p-3 mt-2 text-green-400">
                  pip install -r requirements.txt
                </code>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center font-bold text-green-500 flex-shrink-0">3</div>
              <div>
                <h4 className="font-medium text-gray-200 text-lg">Add API Keys</h4>
                <p className="text-gray-400 mt-1">Rename <code>.env.example</code> to <code>.env</code> and add your Gemini, Binance, Reddit, and Twitter API keys.</p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center font-bold text-green-500 flex-shrink-0">4</div>
              <div>
                <h4 className="font-medium text-gray-200 text-lg">Run the Dashboard</h4>
                <p className="text-gray-400 mt-1">Start the Streamlit interface by running:</p>
                <code className="block bg-black border border-gray-800 rounded p-3 mt-2 text-green-400">
                  streamlit run dashboard/app.py
                </code>
              </div>
            </div>
          </div>
        </div>

        {/* Alternative Option */}
        <div className="text-center pt-4">
          <p className="text-gray-400">
            Want to run it directly in this browser instead? <br/>
            <span className="text-white font-medium">Ask me to "Rewrite the dashboard in Next.js and TypeScript"</span> and I can convert the Python Streamlit app into a full-stack web app that works right here!
          </p>
        </div>

      </div>
    </div>
  );
}
