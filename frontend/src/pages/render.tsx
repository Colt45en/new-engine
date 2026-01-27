import RenderView from '@/components/RenderView';

export default function Render() {
  return (
    <div className="h-screen bg-gray-900">
      <RenderView clientId="client-main" />
    </div>
  );
}
