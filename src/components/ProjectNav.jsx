import { Link, useLocation } from 'react-router-dom';
import { ArrowLeft, ArrowRight, LayoutGrid } from 'lucide-react';
import { portfolioProjects, projectCover, projectPath } from '../data/portfolioProjects';
import './portfolio.css';

// Previous / all / next, in the same order as the Work page.
export default function ProjectNav() {
  const { pathname } = useLocation();
  const at = portfolioProjects.findIndex((p) => projectPath(p) === pathname.replace(/\/$/, ''));
  if (at < 0) return null;
  const total = portfolioProjects.length;
  const side = (project, label, icon) => (
    <Link to={projectPath(project)} className={`pf-nav-link pf-nav-link--${label.toLowerCase()}`}>
      {project.image && <img src={projectCover(project)} alt="" loading="lazy" decoding="async" />}
      <span>
        <small>{icon} {label}</small>
        <strong>{project.title.split(' — ')[0]}</strong>
      </span>
    </Link>
  );

  return (
    <nav className="pf-nav" aria-label="Browse projects">
      {side(portfolioProjects[(at - 1 + total) % total], 'Previous', <ArrowLeft size={14} />)}
      <Link to="/projects" className="pf-nav-all"><LayoutGrid size={18} /> All work</Link>
      {side(portfolioProjects[(at + 1) % total], 'Next', <ArrowRight size={14} />)}
    </nav>
  );
}
