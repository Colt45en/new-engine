import { WebSocketService } from '@/services/websocketService';
import React, { useState } from 'react';

interface RenderViewProps {
  clientId: string;
}

export const RenderView: React.FC<RenderViewProps> = ({ clientId }) => {
  const [iframeContent, setIframeContent] = useState<string>('');
  const [ws, setWs] = React.useState<WebSocketService | null>(null);

  React.useEffect(() => {
    const wsService = new WebSocketService(clientId);
    wsService.connect().then(() => {
      setWs(wsService);
      
      // Listen for vision mirror updates
      wsService.on('vision:mirror', (message: any) => {
        setIframeContent(message.content);
      });
    }).catch(console.error);

    return () => {
      if (ws) {
        ws.disconnect();
      }
    };
  }, [clientId]);

  const sendMirrorUpdate = () => {
    if (ws && ws.isConnected()) {
      ws.send({
        type: 'vision:mirror',
        content: 'Mirror content here',
        timestamp: new Date().toISOString(),
      });
    }
  };

  return (
    <div className="w-full h-full flex flex-col">
      <div className="bg-gray-800 p-4 border-b border-gray-700">
        <button
          onClick={sendMirrorUpdate}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded"
        >
          Update Mirror View
        </button>
      </div>
      
      <div className="flex-1 bg-black relative">
        {/* Canvas or iframe for rendering */}
        <canvas
          id="renderCanvas"
          className="w-full h-full"
        />
        
        {/* Mirror view iframe */}
        {iframeContent && (
          <iframe
            className="absolute top-4 right-4 w-64 h-48 border-2 border-green-500 rounded"
            srcDoc={iframeContent}
            sandbox={{
              allowScripts: true,
              allowSameOrigin: true,
            } as any}
          />
        )}
      </div>
    </div>
  );
};

export default RenderView;
