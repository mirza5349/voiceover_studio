import { useEffect } from 'react';
import Sidebar from './components/Sidebar';
import TopBar from './components/TopBar';
import ModeTabs from './components/ModeTabs';
import TextInputPanel from './components/TextInputPanel';
import VoicePreviewCard from './components/VoicePreviewCard';
import VoiceSettingsPanel from './components/VoiceSettingsPanel';
import GeneratedAudioList from './components/GeneratedAudioList';
import BottomPlayer from './components/BottomPlayer';
import Toast from './components/Toast';
import { useStudio } from './store/useStudio';

export default function App() {
  const loadVoices = useStudio((s) => s.loadVoices);
  const loadAudios = useStudio((s) => s.loadAudios);
  const loadStorage = useStudio((s) => s.loadStorage);

  useEffect(() => {
    void loadVoices();
    void loadAudios();
    void loadStorage();
  }, [loadVoices, loadAudios, loadStorage]);

  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <Sidebar />

      <div className="flex flex-col flex-1 min-w-0">
        <main className="flex-1 overflow-y-auto pb-6">
          <TopBar />

          <div className="px-6 lg:px-8 mt-5">
            <ModeTabs />
          </div>

          <div className="px-6 lg:px-8 mt-5 grid gap-5 grid-cols-1 lg:grid-cols-[minmax(0,1fr)_auto]">
            <div className="flex flex-col gap-5 min-w-0">
              <div className="grid gap-4 grid-cols-1 lg:grid-cols-[minmax(0,1.7fr)_minmax(260px,1fr)]">
                <TextInputPanel />
                <VoicePreviewCard />
              </div>

              <div id="generated-audios">
                <GeneratedAudioList />
              </div>
            </div>

            <VoiceSettingsPanel />
          </div>
        </main>

        <BottomPlayer />
      </div>

      <Toast />
    </div>
  );
}
