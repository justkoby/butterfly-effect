import { useRef, useState } from 'react';
import { ArrowLeft, ArrowRight, X } from 'lucide-react';
import './portfolio.css';

// Image that opens full screen. The viewer steps through every ZoomImage on
// the page, so a project can be browsed like a book. Esc closes it.
export default function ZoomImage({ src, alt, width, height }) {
  const dialogRef = useRef(null);
  const [view, setView] = useState(null);

  const pageImages = () => [...document.querySelectorAll('.pf-zoom > img')].map((img) => ({ src: img.getAttribute('src'), alt: img.alt }));
  const open = (event) => {
    const buttons = [...document.querySelectorAll('.pf-zoom')];
    setView({ images: pageImages(), at: buttons.indexOf(event.currentTarget) });
    dialogRef.current.showModal();
  };
  const step = (d) => setView((v) => ({ ...v, at: (v.at + d + v.images.length) % v.images.length }));
  const current = view?.images[view.at];

  return (
    <>
      <button type="button" className="pf-zoom" onClick={open} aria-label={`View full screen: ${alt}`}>
        <img src={src} alt={alt} width={width} height={height} loading="lazy" decoding="async" />
      </button>
      <dialog
        ref={dialogRef}
        className="pf-viewer"
        aria-label="Image viewer"
        onClose={() => setView(null)}
        onClick={(e) => { if (!e.target.closest('button, img')) dialogRef.current.close(); }}
        onKeyDown={(e) => {
          if (e.key === 'ArrowRight') step(1);
          if (e.key === 'ArrowLeft') step(-1);
        }}
      >
        {current && (
          <>
            <div className="pf-viewer-stage"><img src={current.src} alt={current.alt} /></div>
            <div className="pf-viewer-bar">
              <button type="button" aria-label="Previous image" onClick={() => step(-1)}><ArrowLeft size={18} /></button>
              <span aria-live="polite">{view.at + 1} / {view.images.length}</span>
              <button type="button" aria-label="Next image" onClick={() => step(1)}><ArrowRight size={18} /></button>
              <button type="button" aria-label="Close viewer" onClick={() => dialogRef.current.close()}><X size={18} /></button>
            </div>
          </>
        )}
      </dialog>
    </>
  );
}
