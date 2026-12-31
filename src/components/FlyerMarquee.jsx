import { useState } from 'react';
import { Pause, Play } from 'lucide-react';
import SmartVideo from './SmartVideo';
import './FlyerMarquee.css';

// Each card takes its width from the artwork, so nothing is cropped.
const ROW_1 = [
  { src: '/optimized/flyers-dstv-poster-copy-v3-1000.webp', title: 'DSTV Campaign', width: 800, height: 1000 },
  { src: '/FLYERS/Mannequin_rotating_in_studio_20260909234320.mp4', title: 'Studio Motion — 3D Visual', width: 1280, height: 720, video: true },
  { src: '/optimized/flyers-creative-industry-01-1000.webp', title: 'Creative Industry Night', width: 1000, height: 1000 },
  { src: '/optimized/flyers-grasag-dinner-flyer-v3-copy-1000.webp', title: 'GRASAG Annual Dinner', width: 800, height: 1000 },
  { src: '/optimized/flyers-main-poster-copy-1000.webp', title: 'Cultural Festival Poster', width: 1000, height: 1000 },
  { src: '/FLYERS/the_logo_on_the_girls_shirt_ha.mp4', title: 'Brand Motion — Apparel', width: 1280, height: 720, video: true },
  { src: '/optimized/flyers-business-startups-01-1000.webp', title: 'Business Startups Forum', width: 1000, height: 1000 },
];

const ROW_2 = [
  { src: '/optimized/flyers-flyer-01-1000.webp', title: 'Brand Activation Flyer', width: 1000, height: 1000 },
  { src: '/optimized/flyers-poster-for-social-media-01-1000.webp', title: 'Social Campaign Series', width: 1000, height: 1000 },
  { src: '/FLYERS/WhatsApp Video 2026-08-27 at 12.45.15 PM (1).mp4', title: 'Brand Motion Experiment', width: 576, height: 1024, video: true },
  { src: '/optimized/flyers-poster-01-01-01-01-1000.webp', title: 'Event Collateral', width: 1000, height: 1000 },
  { src: '/optimized/flyers-speaker-copy-1000.webp', title: 'Keynote Speaker Showcase', width: 800, height: 1000 },
  { src: '/optimized/flyers-design-copy-1000.webp', title: 'Design Series Flyer', width: 800, height: 1000 },
  { src: '/optimized/flyers-grasag-dinner-flyer-copy-1000.webp', title: 'Institutional Gala Night', width: 1000, height: 1000 },
];

export default function FlyerMarquee() {
  const [paused, setPaused] = useState(false);

  return (
    <section className={`fm-section${paused ? ' is-paused' : ''}`} aria-label="Flyers and motion gallery">
      <div className="fm-rows">
        {[ROW_1, ROW_2].map((row, r) => (
          <div key={r} className="fm-track">
            {/* Two identical groups; animating -50% moves exactly one group. */}
            {[0, 1].map((copy) => (
              <div key={copy} className="fm-group" aria-hidden={copy === 1 ? 'true' : undefined}>
                {row.map((item) => (
                  <div key={item.src} className="fm-card" style={{ aspectRatio: `${item.width} / ${item.height}` }}>
                    {item.video
                      ? <SmartVideo src={item.src} ariaLabel={item.title} paused={paused} />
                      : <img src={item.src} alt={item.title} loading="lazy" decoding="async" />}
                  </div>
                ))}
              </div>
            ))}
          </div>
        ))}
      </div>
      <button type="button" className="fm-toggle" aria-label={paused ? 'Play motion' : 'Pause motion'} onClick={() => setPaused(!paused)}>
        {paused ? <Play size={15} /> : <Pause size={15} />}
      </button>
    </section>
  );
}
