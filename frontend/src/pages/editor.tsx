
export default function Editor() {
  return (
    <div className="h-screen bg-gray-900 text-white flex flex-col">
      <div className="flex-1 flex gap-4 p-4">
        {/* Entity Hierarchy */}
        <div className="w-64 bg-gray-800 rounded-lg p-4">
          <h2 className="text-xl font-bold mb-4">Entities</h2>
          <div className="text-gray-400">No entities loaded</div>
        </div>

        {/* Main Editor Canvas */}
        <div className="flex-1 bg-gray-800 rounded-lg p-4">
          <h2 className="text-xl font-bold mb-4">Editor Canvas</h2>
          <div className="w-full h-full bg-gray-900 rounded border border-gray-700 flex items-center justify-center">
            <p className="text-gray-500">Canvas area</p>
          </div>
        </div>

        {/* Properties Panel */}
        <div className="w-64 bg-gray-800 rounded-lg p-4">
          <h2 className="text-xl font-bold mb-4">Properties</h2>
          <div className="text-gray-400">Select an entity to edit properties</div>
        </div>
      </div>
    </div>
  );
}
