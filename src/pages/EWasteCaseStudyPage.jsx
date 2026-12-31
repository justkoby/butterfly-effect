import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, ArrowUpRight, Maximize2, X } from 'lucide-react';
import SEO from '../components/SEO';
import ProjectNav from '../components/ProjectNav';
import useInView from '../hooks/useInView';
import usePrefersReducedMotion from '../hooks/usePrefersReducedMotion';
import './EWasteCaseStudyPage.css';

const CHAPTERS = [
  ['overview', 'Overview'],
  ['challenge', 'Challenge'],
  ['decade', 'The Decade'],
  ['numbers', 'In Numbers'],
  ['approach', 'Design'],
  ['spreads', 'Spreads'],
  ['report', 'Report']
];

// Every fact below comes from the published report; `source` is the printed page number.
const TIMELINE = [
  { year: '2009', title: 'A proposal starts it all', source: 'pp. xiii, 21', text: 'Exploratory toxic-site work begins at Agbogbloshie in May. In July, Green Advocacy Ghana publishes its proposal for controlling the import and management of e-waste.' },
  { year: '2010', title: 'The scrapyard is formalised', source: 'pp. 1, 15', text: 'The Greater Accra Scrap Dealers Association formally establishes the scrapyard on land allocated by the National Youth Authority. A socio-economic and feasibility study of the sector is published.' },
  { year: '2011', title: 'Evidence and a national strategy', source: 'pp. 15–16', text: 'A health assessment tests e-waste workers for 12 heavy metals. The Ghana E-waste Country Assessment and a National Strategy follow in the same year.' },
  { year: '2012', title: 'Training and a draft bill', source: 'pp. 16, 21', text: 'Twelve site investigators are trained to identify contaminated sites, and a draft bill to regulate e-waste is prepared.' },
  { year: '2014', title: 'A recycling centre opens', source: 'p. xiii', text: 'The Agbogbloshie Recycling Centre is established. Motorised cable strippers and a granulator offer an alternative to burning, processing about 25 tonnes of waste cable in the pilot phase.' },
  { year: '2015', title: 'A report for the World Bank', source: 'p. 16', text: 'A technical report on the sustainable management of e-waste in Ghana, prepared for the World Bank, is published.' },
  { year: '2016', title: 'E-waste becomes law', source: 'p. xiv', text: 'The Hazardous and Electronic Waste Control and Management Act (Act 917) is enacted with its accompanying regulations, LI 2250.' },
  { year: '2018', title: 'Paying for safer recycling', source: 'p. xiv', text: 'A pilot incentive system by GIZ and Oeko-Institut runs into 2019, buying about 27.5 tonnes of waste cable. The National Integrated E-Waste Management Programme is launched.' },
  { year: '2020', title: 'Beyond the decade', source: 'pp. xiv, 70', text: 'An expanded incentive system backed by the environment ministry and KfW covers cables, batteries, cathode ray tubes and thermoplastics.' }
];

const STATS = [
  { value: 8, label: 'key studies on e-waste conducted', source: 'p. xiii' },
  { value: 230, prefix: '~', label: 'contaminated sites assessed and reviewed', source: 'p. 22' },
  { value: 27.5, prefix: '~', decimals: 1, label: 'tonnes of cable bought in the 2018–2019 pilot', source: 'p. xiv' },
  { value: 1389, label: 'individual transactions in that pilot', source: 'p. xiv' }
];

const MATERIALS = [
  { label: 'Cables', pounds: 457898 },
  { label: 'Thermoplastics', pounds: 232891 },
  { label: 'Batteries', pounds: 69072 }
];

const SPREADS = [
  { src: '/images/work/e-waste/spread-01.jpg', title: 'Statement from the Executive Director', pages: 'Page x with image plate' },
  { src: '/images/work/e-waste/spread-02.jpg', title: '1.0 Introduction and Proposal Phases', pages: 'Pages 1 and 11' },
  { src: '/images/work/e-waste/spread-03.jpg', title: '3.0 Overview of Proposal Implementation', pages: 'Pages 15–16' },
  { src: '/images/work/e-waste/spread-06-ordered.jpg', title: '4.0 E-Waste Related Studies', pages: 'Pages 21–22' },
  { src: '/images/work/e-waste/spread-04-ordered.jpg', title: '6.0 Beyond the Decade', pages: 'Pages 70–71' }
];

function ChapterNav() {
  const [active, setActive] = useState('');
  const listRef = useRef(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => entries.forEach((e) => e.isIntersecting && setActive(e.target.id)),
      { rootMargin: '-35% 0px -60% 0px' }
    );
    CHAPTERS.forEach(([id]) => observer.observe(document.getElementById(id)));
    return () => observer.disconnect();
  }, []);

  // Keep the current chapter visible in the horizontally scrolling mobile bar
  useEffect(() => {
    const list = listRef.current;
    const link = list.querySelector('[aria-current]');
    if (link) list.scrollLeft = link.offsetLeft - (list.clientWidth - link.offsetWidth) / 2;
  }, [active]);

  return (
    <nav className="ew-chapters" aria-label="Chapters" ref={listRef}>
      {CHAPTERS.map(([id, label]) => (
        <a key={id} href={`#${id}`} aria-current={active === id ? 'location' : undefined}>{label}</a>
      ))}
    </nav>
  );
}

function Timeline() {
  const [index, setIndex] = useState(0);
  const tabsRef = useRef([]);
  const item = TIMELINE[index];

  const select = (next) => {
    const i = (next + TIMELINE.length) % TIMELINE.length;
    setIndex(i);
    const tab = tabsRef.current[i];
    tab.focus({ preventScroll: true });
    const list = tab.parentElement;
    list.scrollLeft = tab.offsetLeft - (list.clientWidth - tab.offsetWidth) / 2;
  };

  const onKeyDown = (e) => {
    const next = { ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: TIMELINE.length - 1 }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    select(next);
  };

  return (
    <div className="ew-timeline">
      <div
        className="ew-years"
        role="tablist"
        aria-label="Milestones by year"
        onKeyDown={onKeyDown}
      >
        {TIMELINE.map((t, i) => (
          <button
            key={t.year}
            ref={(el) => { tabsRef.current[i] = el; }}
            type="button"
            role="tab"
            id={`ew-tab-${t.year}`}
            aria-selected={i === index}
            aria-controls="ew-milestone"
            tabIndex={i === index ? 0 : -1}
            className={i <= index ? 'is-reached' : ''}
            onClick={() => select(i)}
          >
            {t.year}
          </button>
        ))}
      </div>

      <div className="ew-milestone" id="ew-milestone" role="tabpanel" aria-labelledby={`ew-tab-${item.year}`}>
        <div key={item.year} className="ew-milestone-body">
          <span className="ew-milestone-year" aria-hidden="true">{item.year}</span>
          <div>
            <h3>{item.title}</h3>
            <p>{item.text}</p>
            <span className="ew-source">Report, {item.source}</span>
          </div>
        </div>
        <div className="ew-milestone-controls">
          <button type="button" className="ew-icon-btn" aria-label="Previous milestone" disabled={index === 0} onClick={() => setIndex(index - 1)}>
            <ArrowLeft size={18} />
          </button>
          <button type="button" className="ew-icon-btn" aria-label="Next milestone" disabled={index === TIMELINE.length - 1} onClick={() => setIndex(index + 1)}>
            <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}

function CountUp({ value, prefix = '', decimals = 0, run }) {
  const reduced = usePrefersReducedMotion();
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    if (!run || reduced) return undefined;
    let frame;
    let start;
    const tick = (now) => {
      start ??= now;
      const p = Math.min(1, (now - start) / 1200);
      setProgress(1 - (1 - p) ** 3);
      if (p < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [run, reduced]);

  const format = (n) => prefix + n.toLocaleString('en-GB', { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
  return (
    <>
      <span aria-hidden="true">{format(value * (reduced ? 1 : progress))}</span>
      <span className="ew-sr-only">{format(value)}</span>
    </>
  );
}

function Numbers() {
  const [ref, inView] = useInView({ threshold: 0.2 });
  const [barsRef, barsInView] = useInView({ threshold: 0.3 });

  return (
    <>
      <dl className="ew-stats" ref={ref}>
        {STATS.map((s) => (
          <div key={s.label}>
            <dt>{s.label} <span className="ew-source">Report, {s.source}</span></dt>
            <dd><CountUp value={s.value} prefix={s.prefix} decimals={s.decimals} run={inView} /></dd>
          </div>
        ))}
      </dl>

      <figure className={`ew-bars ${barsInView ? 'is-visible' : ''}`} ref={barsRef}>
        <figcaption>
          <h3>Kept out of the fire, 2020–2022</h3>
          <p>Pounds of e-waste bought through the expanded incentive system, which would otherwise have been burnt for metal recovery. A further 67 cathode ray tubes were bought.</p>
        </figcaption>
        <ul>
          {MATERIALS.map((m) => (
            <li key={m.label}>
              <span>{m.label}</span>
              <span className="ew-bar"><i style={{ width: `${(m.pounds / MATERIALS[0].pounds) * 100}%` }} /></span>
              <strong>{m.pounds.toLocaleString('en-GB')} lb</strong>
            </li>
          ))}
        </ul>
        <span className="ew-source">Report, p. 71</span>
      </figure>
    </>
  );
}

function SpreadGallery() {
  const [open, setOpen] = useState(0);
  const dialogRef = useRef(null);
  const spread = SPREADS[open];
  const step = (d) => setOpen((i) => (i + d + SPREADS.length) % SPREADS.length);

  return (
    <>
      <div className="ew-spreads">
        {SPREADS.map((s, i) => (
          <figure key={s.src} className="spread-display">
            <button
              type="button"
              className="spread-frame ew-spread-btn"
              aria-label={`Enlarge spread: ${s.title}`}
              onClick={() => { setOpen(i); dialogRef.current.showModal(); }}
            >
              <img src={s.src} alt="" className="spread-img" loading="lazy" width="1920" height="1357" />
              <span className="ew-zoom" aria-hidden="true"><Maximize2 size={16} /></span>
            </button>
            <figcaption className="spread-caption">
              <span className="spread-caption-title">{s.title}</span>
              <span>{s.pages}</span>
            </figcaption>
          </figure>
        ))}
      </div>

      <dialog
        ref={dialogRef}
        className="ew-viewer"
        aria-label="Spread viewer"
        onKeyDown={(e) => {
          if (e.key === 'ArrowRight') step(1);
          if (e.key === 'ArrowLeft') step(-1);
        }}
        onClick={(e) => { if (e.target === e.currentTarget) e.currentTarget.close(); }}
      >
        <div className="ew-viewer-bar">
          <p aria-live="polite"><strong>{spread.title}</strong> {spread.pages} · {open + 1} of {SPREADS.length}</p>
          <button type="button" className="ew-icon-btn" aria-label="Previous spread" onClick={() => step(-1)}><ArrowLeft size={18} /></button>
          <button type="button" className="ew-icon-btn" aria-label="Next spread" onClick={() => step(1)}><ArrowRight size={18} /></button>
          <button type="button" className="ew-icon-btn" aria-label="Close viewer" onClick={() => dialogRef.current.close()}><X size={18} /></button>
        </div>
        <div className="ew-viewer-stage" key={spread.src}>
          <img src={spread.src} alt={`${spread.title}, ${spread.pages}`} />
        </div>
      </dialog>
    </>
  );
}

export default function EWasteCaseStudyPage() {
  const projectTitle = "A Decade of Pioneering E-Waste Management in Ghana";
  const projectSubtitle = "Local Initiatives and the Strength of Partnerships";
  const coverImage = "/A%20DECADE%20OF%20PIONEERING%20E-WASTE%20MANAGEMENT%20IN%20GHANA.jpg";
  const reportDriveUrl = "https://drive.google.com/file/d/1kiBisS-FrrkUwa-ionpx0utE86uzPEwC/view";
  const publicationsFolderUrl = "https://drive.google.com/drive/folders/14t-KidUoHbsw8q2S5igdXSKBOyjVuTu7";

  return (
    <div className="editorial-case-study">
      <SEO 
        title={`${projectTitle} — Institutional Publication Case Study | Butterfly Effect Concepts`}
        description="A Decade of Pioneering E-Waste Management in Ghana (2009–2019) — Editorial design and long-form institutional publication system created by Butterfly Effect Concepts in Accra, Ghana."
        image="/optimized/covers/e-waste-management-report.webp"
        path="/work/e-waste-management-report"
        type="article"
        keywords="E-Waste Ghana report, editorial design Accra, publication design Ghana, Green Advocacy Ghana, institutional publication, book design, Butterfly Effect Concepts"
        schema={{
          '@context': 'https://schema.org',
          '@type': 'CreativeWork',
          'name': projectTitle,
          'headline': `${projectTitle} — ${projectSubtitle}`,
          'description': 'A 110-page institutional publication documenting ten years of pioneering electronic waste management, environmental policy milestones, and sustainable recycling frameworks in Ghana.',
          'image': `https://butterflyeffectconcepts.com${coverImage}`,
          'url': 'https://butterflyeffectconcepts.com/work/e-waste-management-report',
          'author': {
            '@type': 'Organization',
            'name': 'Butterfly Effect Concepts',
            'url': 'https://butterflyeffectconcepts.com'
          },
          'publisher': {
            '@type': 'Organization',
            'name': 'Green Advocacy Ghana and project partners'
          },
          'inLanguage': 'en'
        }}
      />

      <div className="editorial-container">
        {/* Breadcrumb Navigation */}
        <nav className="editorial-back-nav" aria-label="Back to Selected Work">
          <Link to="/projects" className="editorial-back-link">
            <ArrowLeft size={16} /> Back to Selected Work
          </Link>
        </nav>

        {/* 1. HERO SECTION */}
        <header className="editorial-hero">
          <div className="editorial-hero-content">
            <div className="editorial-eyebrow-badge">
              <span className="eyebrow-tag">INSTITUTIONAL PUBLICATION</span>
              <span className="eyebrow-year">2009–2019</span>
            </div>

            <h1 className="editorial-hero-title">
              {projectTitle}
            </h1>

            <p className="editorial-hero-subtitle">
              {projectSubtitle}
            </p>

            <div className="editorial-hero-role">
              Editorial Design · Long-form Publication · Institutional Communications
            </div>

            <div className="editorial-hero-actions">
              <a
                href={reportDriveUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="cta-button"
              >
                View Full Report <ArrowUpRight size={16} />
              </a>
              <a
                href={publicationsFolderUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="outline-button"
              >
                View More Publications <ArrowUpRight size={16} />
              </a>
            </div>
          </div>

          <div className="editorial-hero-visual">
            <div className="report-cover-wrapper">
              <img 
                src={coverImage} 
                alt={`${projectTitle} cover`}
                className="report-cover-img"
                loading="eager"
              />
            </div>
          </div>
        </header>

        <ChapterNav />

        {/* 2. PROJECT OVERVIEW */}
        <section id="overview" className="editorial-overview-section" aria-labelledby="overview-heading">
          <div>
            <span className="section-editorial-eyebrow">Executive Summary</span>
            <h2 id="overview-heading" className="section-editorial-heading" style={{ marginBottom: '1.75rem' }}>
              Project Overview
            </h2>
            <p className="overview-lead-text">
              This long-form institutional publication documents a decade of pioneering work in Ghana’s e-waste management sector. The design system was developed to organise complex research, policy milestones, institutional contributions, photography, technical content and partner information into a clear and consistent publication experience.
            </p>
          </div>

          <aside className="overview-meta-card" aria-label="Project Details">
            <div className="meta-group">
              <span className="meta-label">Client / Organisation</span>
              <p className="meta-value">Green Advocacy Ghana and project partners</p>
            </div>

            <div className="meta-group">
              <span className="meta-label">Project Type</span>
              <p className="meta-value">Institutional Publication</p>
            </div>

            <div className="meta-group">
              <span className="meta-label">Scope</span>
              <div className="meta-tags-list">
                <span className="meta-tag">Editorial Design</span>
                <span className="meta-tag">Publication Layout</span>
                <span className="meta-tag">Information Hierarchy</span>
                <span className="meta-tag">Image Treatment</span>
                <span className="meta-tag">Typography</span>
                <span className="meta-tag">Print-ready Production</span>
              </div>
            </div>

            <div className="meta-group">
              <span className="meta-label">Length</span>
              <p className="meta-value">110 Pages</p>
            </div>

            <div className="meta-group">
              <span className="meta-label">Format</span>
              <p className="meta-value">Print + Digital PDF</p>
            </div>
          </aside>
        </section>

        {/* 3. DESIGN CHALLENGE */}
        <section id="challenge" className="editorial-challenge-section" aria-labelledby="challenge-heading">
          <div>
            <span className="section-editorial-eyebrow">Context &amp; Complexity</span>
            <h2 id="challenge-heading" className="section-editorial-heading">
              The Challenge
            </h2>
          </div>
          <div>
            <p className="challenge-editorial-copy">
              The publication contained extensive historical, technical, policy and institutional content spanning multiple years and organisations. The challenge was to create a system that could handle dense information while maintaining readability, structure, credibility and visual consistency across more than 100 pages.
            </p>
          </div>
        </section>

        {/* THE DECADE: interactive timeline */}
        <section id="decade" className="ew-section" aria-labelledby="decade-heading">
          <span className="section-editorial-eyebrow">Inside the Report</span>
          <h2 id="decade-heading" className="section-editorial-heading">Ten Years, Step by Step</h2>
          <p className="ew-intro">Choose a year to follow how a local proposal became national law and a working recycling system.</p>
          <Timeline />
        </section>

        {/* IN NUMBERS */}
        <section id="numbers" className="ew-section" aria-labelledby="numbers-heading">
          <span className="section-editorial-eyebrow">Inside the Report</span>
          <h2 id="numbers-heading" className="section-editorial-heading">The Work in Numbers</h2>
          <p className="ew-intro">Figures achieved by Green Advocacy Ghana and its partners, as documented in the publication we designed.</p>
          <Numbers />
        </section>

        {/* 4. DESIGN APPROACH */}
        <section id="approach" className="editorial-approach-section" aria-labelledby="approach-heading">
          <div>
            <span className="section-editorial-eyebrow">Strategic Methodology</span>
            <h2 id="approach-heading" className="section-editorial-heading">
              Design Approach
            </h2>
          </div>

          <div className="approach-grid">
            <div className="approach-item">
              <span className="approach-item-num">01 / ARCHITECTURE</span>
              <h3 className="approach-item-title">Editorial Hierarchy</h3>
              <p className="approach-item-desc">
                Clear chapter structures, headings, pull quotes and navigation systems.
              </p>
            </div>

            <div className="approach-item">
              <span className="approach-item-num">02 / CONTINUITY</span>
              <h3 className="approach-item-title">Long-form Consistency</h3>
              <p className="approach-item-desc">
                A repeatable page system designed to remain coherent across 110 pages.
              </p>
            </div>

            <div className="approach-item">
              <span className="approach-item-num">03 / TONALITY</span>
              <h3 className="approach-item-title">Institutional Visual Language</h3>
              <p className="approach-item-desc">
                A restrained, professional aesthetic suitable for government, development and research audiences.
              </p>
            </div>

            <div className="approach-item">
              <span className="approach-item-num">04 / PACING</span>
              <h3 className="approach-item-title">Photography &amp; Content Balance</h3>
              <p className="approach-item-desc">
                Strong use of imagery, whitespace and structured layouts to prevent dense content from feeling overwhelming.
              </p>
            </div>
          </div>
        </section>

        {/* 5. SELECTED SPREADS */}
        <section id="spreads" className="editorial-spreads-section" aria-labelledby="spreads-heading">
          <div className="spreads-intro-bar">
            <div>
              <span className="section-editorial-eyebrow">Publication Showcase</span>
              <h2 id="spreads-heading" className="section-editorial-heading">
                Selected Spreads
              </h2>
            </div>
            <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem', maxWidth: '420px' }}>
              Select a spread to enlarge it and page through the publication.
            </p>
          </div>

          <SpreadGallery />
        </section>

        {/* 6. KEY DESIGN FEATURES (PUBLICATION SYSTEM) */}
        <section className="editorial-system-section" aria-labelledby="system-heading">
          <div>
            <span className="section-editorial-eyebrow">Core Components</span>
            <h2 id="system-heading" className="section-editorial-heading">
              Publication System
            </h2>
          </div>

          <div className="system-features-list">
            <div className="system-feature-item">
              <h3 className="feature-title">Typography</h3>
              <p className="feature-desc">
                Structured type hierarchy for long-form reading.
              </p>
            </div>

            <div className="system-feature-item">
              <h3 className="feature-title">Section Architecture</h3>
              <p className="feature-desc">
                Clear chapter openings and recurring visual systems.
              </p>
            </div>

            <div className="system-feature-item">
              <h3 className="feature-title">Data &amp; Technical Content</h3>
              <p className="feature-desc">
                Layouts designed to accommodate tables, technical information and institutional material.
              </p>
            </div>

            <div className="system-feature-item">
              <h3 className="feature-title">Brand Integration</h3>
              <p className="feature-desc">
                Partner logos, environmental imagery and project branding integrated consistently.
              </p>
            </div>
          </div>
        </section>

        {/* 7. DELIVERABLES */}
        <section className="editorial-deliverables-section" aria-labelledby="deliverables-heading">
          <div>
            <span className="section-editorial-eyebrow">Project Output</span>
            <h2 id="deliverables-heading" className="section-editorial-heading">
              Deliverables
            </h2>
          </div>

          <div className="deliverables-grid">
            {[
              '110-page publication layout',
              'Cover design',
              'Interior editorial system',
              'Chapter and section design',
              'Image treatment',
              'Typography system',
              'Partner and institutional branding',
              'Print-ready PDF',
              'Digital publication PDF'
            ].map((item, idx) => (
              <div key={idx} className="deliverable-item">
                <span className="deliverable-bullet" />
                <span>{item}</span>
              </div>
            ))}
          </div>
        </section>

        {/* 8. FINAL CLOSING CTA */}
        <section id="report" className="editorial-closing-section" aria-labelledby="closing-heading">
          <span className="section-editorial-eyebrow" style={{ marginBottom: '1rem' }}>Complete Archive</span>
          <h2 id="closing-heading" className="closing-heading">
            View the Full Publication
          </h2>
          <p className="closing-text">
            Explore the complete report and the broader publication work by Butterfly Effect Concepts.
          </p>

          <div className="closing-actions">
            <a
              href={reportDriveUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="cta-button"
            >
              View Full Report <ArrowUpRight size={16} />
            </a>
            <a
              href={publicationsFolderUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="outline-button"
            >
              Browse Publications <ArrowUpRight size={16} />
            </a>
          </div>

          <Link to="/projects" className="closing-back-link">
            <ArrowLeft size={16} /> Back to Selected Work
          </Link>
        </section>
      </div>
      <ProjectNav />
    </div>
  );
}
