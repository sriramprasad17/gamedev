import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  ClipboardCheck,
  Clock,
  Compass,
  Layers,
  Target,
  FlaskConical,
  Scale,
} from 'lucide-react';
import api from '../services/api';
import { PublicLayout } from '../layouts/PublicLayout';
import { FrameworkLogo } from '../components/FrameworkLogo';
import { GamingBackground } from '../components/GamingBackground';
import { useAuth } from '../context/AuthContext';

const OBJECTIVES = [
  {
    icon: Compass,
    title: 'Structured Beginner Curriculum',
    text: 'Guide newcomers through 20 standardized learning modules and 20 hands-on practical tasks across four leading game engines.',
  },
  {
    icon: Clock,
    title: 'Verified Active Time Tracking',
    text: 'Capture real session study durations with tab-visibility pause safeguards rather than inflating idle open-tab time.',
  },
  {
    icon: ClipboardCheck,
    title: 'Pre-Test & Post-Test Evaluation',
    text: 'Measure conceptual improvement quantitatively using matched topic assessments with immutable timestamped attempt logs.',
  },
  {
    icon: BarChart3,
    title: 'Objective Research Analytics',
    text: 'Visualize completion rates, learning hours, difficulty ratings, and pre/post score gains with clear separation of demo vs real records.',
  },
];

export function HomePage() {
  const { isAuthenticated } = useAuth();
  const [frameworks, setFrameworks] = useState([]);
  const [apiError, setApiError] = useState('');

  useEffect(() => {
    api
      .get('/frameworks')
      .then((res) => setFrameworks(res.data.frameworks || []))
      .catch(() =>
        setApiError(
          'Live framework catalog could not be loaded right now. Start the Flask backend on port 5001 to explore interactive data.'
        )
      );
  }, []);

  return (
    <PublicLayout>
      <GamingBackground />
      <div style={{ position: 'relative', zIndex: 1 }}>
      {/* Hero */}
      <section style={{ padding: '72px 0 56px' }}>
        <div className="container">
          <div style={{ maxWidth: 820, margin: '0 auto', textAlign: 'center' }} className="animate-enter">
            <span className="badge mb-4">
              <span className="live-dot" /> B.Tech CSE Capstone Research Platform
            </span>
            <h1
              style={{
                fontSize: 'clamp(2.2rem, 5vw, 3.6rem)',
                fontWeight: 700,
                lineHeight: 1.08,
                letterSpacing: '-0.03em',
              }}
            >
              Beginner Game Development Framework{' '}
              <span
                style={{
                  color: '#a1a1aa',
                  fontWeight: 600,
                }}
              >
                Learning Progression Analysis
              </span>
            </h1>
            <p
              style={{
                marginTop: 20,
                fontSize: 'clamp(1rem, 1.8vw, 1.15rem)',
                maxWidth: 680,
                marginLeft: 'auto',
                marginRight: 'auto',
                color: '#94a3b8',
              }}
            >
              Learn Unity, Unreal Engine, Godot, and Cocos2d side-by-side through guided
              beginner modules, hands-on tasks, pre/post assessments, and real database-backed
              progression visualizations.
            </p>
            <div className="flex justify-center flex-wrap gap-3 mt-6" style={{ marginTop: 32 }}>
              <Link
                to={isAuthenticated ? '/frameworks' : '/register'}
                className="btn btn-primary btn-lg"
              >
                Start Learning <ArrowRight size={17} />
              </Link>
              <Link to="/comparison" className="btn btn-secondary btn-lg">
                <Scale size={17} /> View Comparison Dashboard
              </Link>
              {!isAuthenticated && (
                <Link to="/login" className="btn btn-ghost btn-lg">
                  Log In
                </Link>
              )}
            </div>
          </div>

          {/* Metrics Strip */}
          <div className="grid-4 mt-6" style={{ marginTop: 52 }}>
            {[
              { label: 'Game Frameworks', value: '4' },
              { label: 'Learning Modules', value: '20' },
              { label: 'Practical Tasks', value: '20' },
              { label: 'Matched MCQ Items', value: '40' },
            ].map((item, idx) => (
              <div
                key={item.label}
                className={`card stat-card animate-enter stagger-${idx + 1}`}
                style={{ textAlign: 'center', padding: '18px' }}
              >
                <div className="stat-value" style={{ marginTop: 0 }}>
                  {item.value}
                </div>
                <div className="stat-label">{item.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* About */}
      <section id="about" style={{ padding: '48px 0' }}>
        <div className="container">
          <div className="card card-elevated" style={{ padding: '36px' }}>
            <div className="grid-2" style={{ alignItems: 'center', gap: 32 }}>
              <div>
                <span className="badge badge-purple mb-3">
                  <Target size={12} /> About The Research Project
                </span>
                <h2 style={{ fontSize: 28, marginTop: 6 }}>
                  Evidence-based insights into how beginners learn game engines
                </h2>
                <p className="mt-4">
                  Choosing a first game development framework is often driven by online
                  opinions rather than empirical learning data. This capstone platform gives
                  students identical beginner milestones across four distinct paradigms—Unity
                  (C#), Unreal Engine (Blueprints/C++), Godot (GDScript), and Cocos2d
                  (Scene Graph)—so educators and learners can examine actual time spent,
                  perceived difficulty, task completion, and knowledge gain objectively.
                </p>
              </div>
              <div className="flex-col gap-3">
                {[
                  { label: '1. Baseline Assessment', desc: 'Complete a 5-question topic-aligned Pre-Test before opening modules.' },
                  { label: '2. Hands-On Practice', desc: 'Study 5 modules and complete 5 timed practical tasks with difficulty ratings.' },
                  { label: '3. Knowledge Gain Check', desc: 'Take the matched Post-Test to record measurable conceptual improvement.' },
                  { label: '4. Cross-Engine Comparison', desc: 'Compare outcomes objectively using Chart.js dashboards backed by MySQL.' },
                ].map((step) => (
                  <div
                    key={step.label}
                    style={{
                      padding: '14px 16px',
                      borderRadius: 'var(--radius-md)',
                      background: '#0b0b0b',
                      border: '1px solid var(--border-subtle)',
                    }}
                  >
                    <strong className="text-sm" style={{ color: '#e2e8f0' }}>
                      {step.label}
                    </strong>
                    <p className="text-xs mt-1" style={{ marginTop: 4 }}>
                      {step.desc}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Objectives */}
      <section id="objectives" style={{ padding: '48px 0' }}>
        <div className="container">
          <div style={{ textAlign: 'center', marginBottom: 32 }}>
            <h2 style={{ fontSize: 30 }}>Project Objectives</h2>
            <p className="mt-2" style={{ maxWidth: 560, margin: '8px auto 0' }}>
              Designed for reproducible academic evaluation, clean data collection, and an
              intuitive beginner learning workflow.
            </p>
          </div>
          <div className="grid-2">
            {OBJECTIVES.map(({ icon: Icon, title, text }) => (
              <div key={title} className="card card-interactive flex items-start gap-4">
                <div className="stat-icon" style={{ flexShrink: 0 }}>
                  <Icon size={20} />
                </div>
                <div>
                  <h3 style={{ fontSize: 17 }}>{title}</h3>
                  <p className="text-sm mt-2">{text}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Frameworks */}
      <section id="frameworks" style={{ padding: '48px 0 24px' }}>
        <div className="container">
          <div className="flex justify-between items-center flex-wrap gap-3 mb-6">
            <div>
              <span className="badge badge-blue mb-2">
                <Layers size={12} /> Supported Engines
              </span>
              <h2 style={{ fontSize: 30, marginTop: 6 }}>Four Game Development Frameworks</h2>
            </div>
            <Link to={isAuthenticated ? '/frameworks' : '/register'} className="btn btn-secondary">
              Explore All Modules <ArrowRight size={15} />
            </Link>
          </div>

          {apiError && <div className="alert alert-warning mb-4">{apiError}</div>}

          <div className="grid-2">
            {frameworks.map((fw) => (
              <div
                key={fw.id}
                className={`card card-interactive flex-col justify-between gap-4 animate-enter stagger-${(frameworks.indexOf(fw) % 4) + 1}`}
                style={{ borderTop: '1px solid rgba(255,255,255,0.22)' }}
              >
                <div>
                  <div className="flex items-center justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <FrameworkLogo slug={fw.slug} size={46} />
                      <div>
                        <h3 style={{ fontSize: 20 }}>{fw.name}</h3>
                        <span className="text-xs mono text-secondary">
                          {fw.primary_language}
                        </span>
                      </div>
                    </div>
                    <span className="badge badge-muted">{fw.difficulty_label}</span>
                  </div>
                  <p className="text-sm mt-4">{fw.description}</p>
                  <div
                    className="flex flex-wrap gap-2 mt-4 text-xs text-secondary"
                    style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: 12 }}
                  >
                    <span className="badge badge-muted">{fw.module_count} Modules</span>
                    <span className="badge badge-muted">{fw.task_count} Tasks</span>
                    <span className="badge badge-muted">~{fw.estimated_total_hours}h Est.</span>
                  </div>
                </div>
                <Link
                  to={isAuthenticated ? `/frameworks/${fw.slug}` : '/register'}
                  className="btn btn-secondary btn-sm w-full"
                >
                  Start {fw.name} Track <ArrowRight size={14} />
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>
      </div>
    </PublicLayout>
  );
}
