import { Link } from 'react-router-dom';
import { ArrowRight, ArrowUpRight } from 'lucide-react';
import SEO from '../components/SEO';

export default function NotFoundPage() {
  return (
    <section className="section-container" style={{ minHeight: '80vh', padding: '11rem 1.5rem 6rem', textAlign: 'center' }}>
      <SEO title="Page Not Found" description="This page doesn't exist or has moved." noindex />
      <span className="section-subtitle">Error 404</span>
      <h1 className="section-title">This page has flown away</h1>
      <p style={{ color: 'var(--text-secondary)', fontSize: '1.15rem', lineHeight: 1.6, maxWidth: '520px', margin: '0 auto 2.5rem' }}>
        The address may be mistyped, or the page may have moved. Our work is still right here.
      </p>
      <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/projects" className="cta-button">See Our Work <ArrowRight size={18} /></Link>
        <Link to="/" className="outline-button">Go to Homepage <ArrowUpRight size={18} /></Link>
      </div>
    </section>
  );
}
