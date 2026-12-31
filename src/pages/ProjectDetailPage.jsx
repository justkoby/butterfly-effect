import { Navigate, useParams } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';
import SEO from '../components/SEO';
import SmartVideo from '../components/SmartVideo';
import ZoomImage from '../components/ZoomImage';
import ProjectNav from '../components/ProjectNav';
import NotFoundPage from './NotFoundPage';

import { portfolioProjects, projectCover } from '../data/portfolioProjects';

export default function ProjectDetailPage() {
  const { id } = useParams();
  const project = portfolioProjects.find((p) => p.id === id);

  if (!project) return <NotFoundPage />;
  if (project.route) return <Navigate to={project.route} replace />;

  return (
    <div className="project-detail-page" style={{ background: 'var(--bg-primary)', color: 'var(--text-primary)', width: '100%', overflowX: 'hidden' }}>
      <SEO 
        title={`${project.title} — Case Study | Butterfly Effect Concepts`}
        description={`${project.overview || project.description} Created by Butterfly Effect Concepts, creative brand design studio based in Accra, Ghana.`}
        image={projectCover(project)}
        path={`/projects/${project.id}`}
        type="article"
        keywords={`Butterfly Effect Concepts, ${project.title}, ${project.category || 'branding'}, branding studio Accra, visual design case study, Ghana`}
        schema={{
          '@context': 'https://schema.org',
          '@type': 'CreativeWork',
          '@id': `https://butterflyeffectconcepts.com/projects/${project.id}#project`,
          'name': project.title,
          'headline': project.title,
          'description': project.overview || project.description,
          'image': project.image ? (project.image.startsWith('http') ? project.image : `https://butterflyeffectconcepts.com${project.image}`) : 'https://butterflyeffectconcepts.com/cover-idbf-01.jpg',
          'url': `https://butterflyeffectconcepts.com/projects/${project.id}`,
          'creator': {
            '@type': 'Organization',
            '@id': 'https://butterflyeffectconcepts.com/#organization',
            'name': 'Butterfly Effect Concepts',
            'url': 'https://butterflyeffectconcepts.com/'
          },
          'publisher': {
            '@type': 'Organization',
            '@id': 'https://butterflyeffectconcepts.com/#organization',
            'name': 'Butterfly Effect Concepts'
          },
          'inLanguage': 'en'
        }}
      />
      {/* 2. PROJECT HEADER & ACTIONS */}
      <div className="section-container" style={{ maxWidth: '1400px', padding: 'clamp(8.5rem, 13vw, 10.5rem) 1.5rem 0' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            <span style={{ 
              fontSize: '0.85rem', 
              textTransform: 'uppercase', 
              letterSpacing: '0.1em', 
              color: 'var(--accent-secondary)', 
              fontWeight: 700 
            }}>
              {project.category}
            </span>
            {project.status && (
              <span style={{ 
                background: 'rgba(244, 63, 94, 0.15)', 
                color: '#F43F5E', 
                padding: '3px 10px', 
                borderRadius: '100px', 
                fontSize: '0.75rem', 
                fontWeight: 700, 
                textTransform: 'uppercase', 
                letterSpacing: '0.05em' 
              }}>
                {project.status}
              </span>
            )}
            {project.role && (
              <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                • Role: {project.role}
              </span>
            )}
          </div>

          <h1 style={{ fontSize: 'clamp(2.2rem, 5vw, 3.5rem)', fontWeight: 800, margin: '0.25rem 0', letterSpacing: '-0.03em', lineHeight: 1.15 }}>
            {project.title}
          </h1>

          <p style={{ fontSize: '1.2rem', lineHeight: 1.7, color: 'var(--text-secondary)', maxWidth: '850px', margin: 0 }}>
            {project.overview || project.description}
          </p>

          {/* Action Links (Visit Website / View Concept / View Brand Manual / View Brand Presentation) */}
          {(Boolean(project.link && project.link !== '#') || Boolean(project.manualPdf) || Boolean(project.presentationPdf)) && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', marginTop: '1rem' }}>
              {project.link && project.link !== '#' && (
                <a
                  href={project.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="cta-button"
                >
                  {project.linkLabel || 'Visit Website'} <ArrowUpRight size={16} />
                </a>
              )}
              {(project.manualPdf || project.presentationPdf) && (
                <a
                  href={project.presentationPdf || project.manualPdf}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="outline-button"
                >
                  {project.presentationPdf ? 'View Brand Presentation' : 'View Brand Manual'} <ArrowUpRight size={16} />
                </a>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Cover, shown whole */}
      {(project.heroVideo || project.image) && (
        <div className="section-container pd-cover">
          {project.heroVideo
            ? <SmartVideo src={project.heroVideo} poster={project.image} ariaLabel={project.title} />
            : <ZoomImage src={project.image} alt={project.title} />}
        </div>
      )}

      {/* 3. STRUCTURED OVERVIEW CARDS (Challenge, Approach, Outcome) */}
      {(project.challenge || project.approach || project.outcome) && (
        <div className="section-container" style={{ maxWidth: '1100px', margin: '2.5rem auto 3rem', padding: '0 2rem' }}>
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
            gap: '1.5rem',
            padding: '2.25rem',
            background: 'var(--bg-secondary)',
            borderRadius: '20px',
            border: '1px solid var(--border-color)'
          }}>
            {project.challenge && (
              <div>
                <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--accent-secondary)', marginBottom: '0.75rem', fontWeight: 700 }}>The Challenge</h3>
                <p style={{ fontSize: '0.95rem', lineHeight: 1.65, color: 'var(--text-secondary)', margin: 0 }}>{project.challenge}</p>
              </div>
            )}
            {project.approach && (
              <div>
                <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--accent-secondary)', marginBottom: '0.75rem', fontWeight: 700 }}>The Approach</h3>
                <p style={{ fontSize: '0.95rem', lineHeight: 1.65, color: 'var(--text-secondary)', margin: 0 }}>{project.approach}</p>
              </div>
            )}
            {project.outcome && (
              <div>
                <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--accent-secondary)', marginBottom: '0.75rem', fontWeight: 700 }}>The Outcome</h3>
                <p style={{ fontSize: '0.95rem', lineHeight: 1.65, color: 'var(--text-secondary)', margin: 0 }}>{project.outcome}</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 4. VISUAL SECTIONS & CONTENT */}
      <div className="project-sections-container" style={{ padding: '2rem 0' }}>
        {project.sections ? (
          project.sections.map((section, idx) => {
            if (section.type === 'text') {
              return (
                <div key={idx} style={{ textAlign: 'center', maxWidth: '850px', margin: '5rem auto 2.5rem', padding: '0 2rem' }}>
                  {section.title && <h2 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '1.25rem', letterSpacing: '-0.02em', color: 'var(--text-primary)' }}>{section.title}</h2>}
                  {section.subtitle && <p style={{ fontSize: '1.15rem', lineHeight: 1.6, color: 'var(--text-secondary)', margin: 0 }}>{section.subtitle}</p>}
                </div>
              );
            }
            if (section.type === 'presentation-page') {
              return (
                <div key={idx} style={{ width: '100%', maxWidth: '1100px', margin: '3rem auto', padding: '0 1.5rem' }}>
                  <ZoomImage src={section.image} alt={section.title || `${project.title}, page ${idx + 1}`} />
                  {section.title && (
                    <p style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '0.75rem', letterSpacing: '0.04em', textTransform: 'uppercase' }}>
                      {section.title}
                    </p>
                  )}
                </div>
              );
            }
            if (section.type === 'full-image') {
              return section.image ? (
                <div key={idx} className="section-container pd-block">
                  <ZoomImage src={section.image} alt={`${project.title}, design ${idx + 1}`} />
                </div>
              ) : null;
            }
            if (section.type === 'full-video') {
              return (
                <div key={idx} className="section-container pd-block">
                  <SmartVideo src={section.video} ariaLabel={`${project.title}, film`} />
                </div>
              );
            }
            if (section.type === 'grid-2') {
              return (
                <div key={idx} className="section-container pd-block pd-pair">
                  {(section.items || []).filter((item) => item.url).map((item, i) => (
                    item.type === 'video'
                      ? <SmartVideo key={i} src={item.url} ariaLabel={`${project.title}, film ${i + 1}`} />
                      : <ZoomImage key={i} src={item.url} alt={`${project.title}, design ${idx + 1}.${i + 1}`} />
                  ))}
                </div>
              );
            }
            return null;
          })
        ) : (
          /* High-fidelity layout for projects without bespoke custom section arrays */
          <div className="section-container" style={{ maxWidth: '1100px', margin: '1rem auto 4rem', padding: '0 2rem' }}>
            {project.details && (
              <div style={{ background: 'var(--bg-secondary)', padding: '2.5rem', borderRadius: '20px', border: '1px solid var(--border-color)' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: 700, marginBottom: '1.5rem', color: 'var(--text-primary)' }}>System Breakdown</h2>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  {project.details.split('\n').map((line, i) => (
                    <p key={i} style={{ fontSize: '1.05rem', lineHeight: 1.7, color: 'var(--text-secondary)', margin: 0 }}>{line}</p>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <ProjectNav />
    </div>
  );
}
