import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowUpRight, Pause, Play } from 'lucide-react';
import SEO from '../components/SEO';
import SmartVideo from '../components/SmartVideo';
import usePrefersReducedMotion from '../hooks/usePrefersReducedMotion';
import { portfolioProjects, projectCover, projectPath } from '../data/portfolioProjects';
import '../components/portfolio.css';

// Filter name → categories it covers. Names are used in ?filter= links.
const FILTERS = {
  All: /./,
  Branding: /brand|logo/i,
  Campaigns: /campaign|event/i,
  Publications: /publication|presentation/i,
  'Graphic Design': /graphic|logo|artwork|poster/i,
  Websites: /website/i
};
// The Websites tab opens with these, in this order; every other site follows.
const WEBSITE_ORDER = [
  'ug-src-welfare-scheme', 'grasag-upsa', 'democrat-union-of-africa', 'alice-talk-world', 'crex-africa',
  'green-ad-ghana', 'foreign-africa', 'the-bag-shop-gh', 'the-jeans-shop-gh'
];
const websiteRank = (p) => (WEBSITE_ORDER.indexOf(p.id) + 1) || Infinity;

const matching = (name) => {
  const found = portfolioProjects.filter((p) => FILTERS[name].test(p.category));
  if (name !== 'Websites') return found;
  // Brands with campaign covers show their website here instead.
  return found
    .map((p) => (p.site ? { ...p, ...p.site, cover: null, coverVideo: null } : p))
    .sort((a, b) => (websiteRank(a) === websiteRank(b) ? 0 : websiteRank(a) - websiteRank(b)));
};

export default function ProjectsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [paused, setPaused] = useState(false);
  const reduced = usePrefersReducedMotion();
  const requested = searchParams.get('filter');
  const active = Object.hasOwn(FILTERS, requested ?? '') ? requested : 'All';
  const projects = matching(active);
  const visual = projects.filter((p) => p.image);
  const textOnly = projects.filter((p) => !p.image);
  const hasMotion = !reduced && visual.some((p) => p.coverVideo);

  return (
    <div className="pf-page">
      <SEO
        title="Selected Work &amp; Brand Systems — Portfolio | Accra, Ghana"
        description="Explore brand identity, visual systems, packaging, and digital platform case studies created by Butterfly Effect Concepts in Accra, Ghana."
        path="/projects"
        keywords="Butterfly Effect Concepts portfolio, branding portfolio Ghana, graphic design case studies Accra, packaging design portfolio, logo design Accra"
      />

      <header className="pf-header">
        <h1>Selected Work</h1>
        <p>Identities, campaigns, publications and websites from our studio in Accra.</p>
      </header>

      <div className="pf-filters" role="group" aria-label="Filter projects">
        {Object.keys(FILTERS).map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === active}
            onClick={() => {
              setSearchParams(name === 'All' ? {} : { filter: name });
              window.scrollTo(0, 0);
            }}
          >
            {name} <sup>{matching(name).length}</sup>
          </button>
        ))}
        {hasMotion && (
          <button type="button" className="pf-motion" aria-label={paused ? 'Play motion' : 'Pause motion'} onClick={() => setPaused(!paused)}>
            {paused ? <Play size={15} /> : <Pause size={15} />}
          </button>
        )}
      </div>

      {active === 'Publications' && (
        <a className="pf-archive" href="https://drive.google.com/drive/folders/14t-KidUoHbsw8q2S5igdXSKBOyjVuTu7" target="_blank" rel="noopener noreferrer">
          Browse the full publications archive <ArrowUpRight size={16} />
        </a>
      )}

      <ul className="pf-grid">
        {visual.map((p, i) => {
          const [name, detail] = p.title.split(' — ');
          return (
            <li key={p.id} className="pf-card" style={{ '--r': p.ratio }}>
              <Link to={projectPath(p)}>
                <div className="pf-media">
                  {p.coverVideo
                    ? <SmartVideo src={p.coverVideo} poster={projectCover(p)} paused={paused} />
                    : <img src={projectCover(p)} alt="" loading={i < 4 ? 'eager' : 'lazy'} decoding="async" />}
                </div>
                <h2>{name} <ArrowUpRight size={18} aria-hidden="true" /></h2>
                <p>{p.status || detail || p.category}</p>
              </Link>
            </li>
          );
        })}
      </ul>

      {textOnly.length > 0 && (
        <section className="pf-index" aria-labelledby="pf-index-heading">
          <h2 id="pf-index-heading">More websites</h2>
          <ul>
            {textOnly.map((p) => (
              <li key={p.id}>
                <Link to={projectPath(p)}>{p.title} <span>{p.status || p.category}</span> <ArrowUpRight size={18} aria-hidden="true" /></Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
