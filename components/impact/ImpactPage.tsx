'use client';

import Link from 'next/link';
import { motion, useInView, useReducedMotion, animate } from 'framer-motion';
import { useEffect, useMemo, useRef, useState } from 'react';

type Metric = {
  label: string;
  value: number;
  suffix?: string;
  prefix?: string;
  description: string;
  precision?: number;
};

type CaseStudy = {
  industry: string;
  title: string;
  summary: string;
  result: string;
  highlights: string[];
};

type Testimonial = {
  quote: string;
  name: string;
  role: string;
};

type PressMention = {
  outlet: string;
  highlight: string;
};

const metrics: Metric[] = [
  {
    label: 'Average revenue lift within first year',
    value: 152,
    suffix: '%',
    description: 'Measured across product-led growth programs launched since 2021.'
  },
  {
    label: 'Client retention rate over 24 months',
    value: 97,
    suffix: '%',
    description: 'Our partners stay because teams see sustained outcomes, not vanity metrics.'
  },
  {
    label: 'Global markets launched with clients',
    value: 12,
    suffix: ' countries',
    description: 'Coordinated go-to-market activations spanning 3 continents.'
  },
  {
    label: 'Mission-critical releases shipped annually',
    value: 48,
    suffix: '+',
    description: 'Cross-functional pods embedded to deliver secure, scalable releases.'
  }
];

const caseStudies: CaseStudy[] = [
  {
    industry: 'Fintech',
    title: 'Replatformed a consumer investing app for global scale',
    summary:
      'Unified onboarding, compliance, and education into a single experience so customers could invest with confidence.',
    result: '152% increase in funded accounts within six months of launch.',
    highlights: ['11M monthly active users', 'Go-to-market in 3 new regions', 'SOC2 Type II compliance maintained']
  },
  {
    industry: 'Healthtech',
    title: 'Activated a care navigation platform for national providers',
    summary:
      'Deployed an insight layer on top of legacy EMRs and empowered care teams with predictive alerts.',
    result: '32% faster clinical interventions and 19-point NPS lift.',
    highlights: ['FHIR interoperability layer', 'HIPAA compliant infrastructure', '24/7 clinician command center']
  },
  {
    industry: 'Climate & Energy',
    title: 'Launched data tools to optimize distributed energy resources',
    summary:
      'Designed analytics dashboards for operators managing microgrids and EV fleets in real time.',
    result: 'Projected 18% reduction in grid load during peak seasons.',
    highlights: ['Digital twin simulations', 'Edge-to-cloud observability', 'Operator training in 6 weeks']
  }
];

const testimonials: Testimonial[] = [
  {
    quote:
      '“Aperture Labs gave us the momentum we needed. They embedded with our team, made sense of the data, and shipped features our customers now rely on daily.”',
    name: 'Leah Patel',
    role: 'Chief Product Officer, Northstar Finance'
  },
  {
    quote:
      '“From discovery through launch, the Aperture squad kept us anchored to outcomes. Their engineered-to-scale approach helped us cut incident response time in half.”',
    name: 'Malik Chen',
    role: 'VP Engineering, Horizon Health Network'
  }
];

const pressMentions: PressMention[] = [
  {
    outlet: 'TechCrunch',
    highlight: '“Aperture Labs is the quiet force powering fintech apps you already use.”'
  },
  {
    outlet: 'Fast Company',
    highlight: '“One of the top product partners helping enterprises move at startup speed.”'
  },
  {
    outlet: 'Forbes',
    highlight: '“Their outcome-first engagements consistently exceed growth targets.”'
  }
];

const heroHighlights = [
  {
    label: 'Strategy to scale',
    value: 'Partnering from insight to global rollout with accountable squads.'
  },
  {
    label: 'Embedded expertise',
    value: 'Design, engineering, and research leaders working alongside your team.'
  },
  {
    label: 'Outcome obsessed',
    value: 'Engagements tied to metrics that matter—revenue, retention, satisfaction.'
  }
];

const baseTransition = { duration: 0.7, ease: [0.22, 1, 0.36, 1] };

const fadeInProps = (shouldReduceMotion: boolean, delay = 0) => ({
  initial: shouldReduceMotion ? { opacity: 1, y: 0 } : { opacity: 0, y: 28 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, amount: 0.6 },
  transition: { ...baseTransition, delay }
});

export default function ImpactPage() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section className="impact-page" aria-labelledby="impact-title">
      <div className="impact-inner">
        <HeroSection shouldReduceMotion={shouldReduceMotion} />
        <MetricsSection shouldReduceMotion={shouldReduceMotion} />
        <CaseStudiesSection shouldReduceMotion={shouldReduceMotion} />
        <TestimonialsSection shouldReduceMotion={shouldReduceMotion} />
        <CallToActionSection shouldReduceMotion={shouldReduceMotion} />
      </div>
    </section>
  );
}

function HeroSection({ shouldReduceMotion }: { shouldReduceMotion: boolean }) {
  return (
    <motion.section
      className="impact-section impact-hero"
      {...fadeInProps(shouldReduceMotion, 0)}
    >
      <div className="impact-hero-content">
        <motion.span className="impact-hero-eyebrow" {...fadeInProps(shouldReduceMotion, 0.05)}>
          Outcomes
        </motion.span>
        <motion.h1 id="impact-title" className="impact-hero-title" {...fadeInProps(shouldReduceMotion, 0.1)}>
          Impact that moves markets and teams forward.
        </motion.h1>
        <motion.p className="impact-hero-copy" {...fadeInProps(shouldReduceMotion, 0.18)}>
          We operate as an extension of your product organization—turning hard problems into measurable outcomes.
          When we embed squads, you get strategy, delivery, and enablement aligned to the metrics your board cares
          about.
        </motion.p>
        <motion.div className="hero-actions" {...fadeInProps(shouldReduceMotion, 0.26)}>
          <Link href="/contact" className="primary-btn">
            Talk to sales
          </Link>
          <Link href="/work" className="secondary-btn">
            View client stories
          </Link>
        </motion.div>
        <div className="hero-highlight">
          {heroHighlights.map((highlight, index) => (
            <motion.div
              key={highlight.label}
              className="highlight-card"
              {...fadeInProps(shouldReduceMotion, 0.32 + index * 0.08)}
            >
              <span className="highlight-label">{highlight.label}</span>
              <span className="highlight-value">{highlight.value}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.section>
  );
}

function MetricsSection({ shouldReduceMotion }: { shouldReduceMotion: boolean }) {
  return (
    <motion.section className="impact-section impact-metrics" {...fadeInProps(shouldReduceMotion, 0.08)}>
      <motion.h2 {...fadeInProps(shouldReduceMotion, 0.12)}>Numbers we are accountable to</motion.h2>
      <motion.p className="section-lead" {...fadeInProps(shouldReduceMotion, 0.18)}>
        Every engagement is tied to leading and lagging indicators. We design the instrumentation, set the baselines,
        and partner with your teams until the value is realized.
      </motion.p>
      <div className="impact-metrics-grid">
        {metrics.map((metric, index) => (
          <MetricCard key={metric.label} metric={metric} index={index} shouldReduceMotion={shouldReduceMotion} />
        ))}
      </div>
    </motion.section>
  );
}

function MetricCard({
  metric,
  index,
  shouldReduceMotion
}: {
  metric: Metric;
  index: number;
  shouldReduceMotion: boolean;
}) {
  const ref = useRef<HTMLDivElement | null>(null);
  const isInView = useInView(ref, { once: true, amount: 0.6 });
  const [displayValue, setDisplayValue] = useState<number>(() => (shouldReduceMotion ? metric.value : 0));

  useEffect(() => {
    if (!isInView) {
      return;
    }

    if (shouldReduceMotion) {
      setDisplayValue(metric.value);
      return;
    }

    const controls = animate(0, metric.value, {
      duration: 1.6,
      ease: 'easeOut',
      onUpdate: (latest) => {
        setDisplayValue(latest);
      }
    });

    return () => controls.stop();
  }, [isInView, metric.value, shouldReduceMotion]);

  const formattedValue = useMemo(() => {
    if (shouldReduceMotion) {
      return formatMetricValue(metric.value, metric.precision);
    }

    const valueToFormat = metric.precision ? Number(displayValue.toFixed(metric.precision)) : Math.round(displayValue);
    return formatMetricValue(valueToFormat, metric.precision);
  }, [displayValue, metric.precision, metric.value, shouldReduceMotion]);

  return (
    <motion.div
      ref={ref}
      className="metric-card"
      initial={shouldReduceMotion ? { opacity: 1, y: 0 } : { opacity: 0, y: 28 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.6 }}
      transition={{ ...baseTransition, delay: 0.15 + index * 0.08 }}
    >
      <div className="metric-card-content">
        <span className="metric-value">
          {(metric.prefix ?? '') + formattedValue + (metric.suffix ?? '')}
        </span>
        <span className="metric-label">{metric.label}</span>
        <span className="metric-description">{metric.description}</span>
      </div>
    </motion.div>
  );
}

function formatMetricValue(value: number, precision?: number) {
  if (typeof precision === 'number') {
    return value.toFixed(precision);
  }

  return Math.round(value).toLocaleString();
}

function CaseStudiesSection({ shouldReduceMotion }: { shouldReduceMotion: boolean }) {
  return (
    <motion.section className="impact-section impact-case-studies" {...fadeInProps(shouldReduceMotion, 0.12)}>
      <motion.h2 {...fadeInProps(shouldReduceMotion, 0.16)}>Selected client outcomes</motion.h2>
      <motion.p className="section-lead" {...fadeInProps(shouldReduceMotion, 0.22)}>
        From regulated fintech to customer-critical healthcare platforms, we assemble cross-functional teams that ship
        resilient products and transfer capability to your organization.
      </motion.p>
      <div className="case-study-grid">
        {caseStudies.map((study, index) => (
          <motion.article
            key={study.title}
            className="case-study-card"
            initial={shouldReduceMotion ? { opacity: 1, y: 0 } : { opacity: 0, y: 36 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.5 }}
            transition={{ ...baseTransition, delay: 0.18 + index * 0.1 }}
          >
            <div className="case-study-content">
              <span className="case-study-industry">{study.industry}</span>
              <h3 className="case-study-title">{study.title}</h3>
              <p className="case-study-result">{study.result}</p>
              <p className="case-study-summary">{study.summary}</p>
              <div className="case-study-metrics">
                {study.highlights.map((highlight) => (
                  <span key={highlight} className="case-study-tag">
                    {highlight}
                  </span>
                ))}
              </div>
            </div>
          </motion.article>
        ))}
      </div>
    </motion.section>
  );
}

function TestimonialsSection({ shouldReduceMotion }: { shouldReduceMotion: boolean }) {
  return (
    <motion.section className="impact-section impact-testimonials" {...fadeInProps(shouldReduceMotion, 0.14)}>
      <motion.h2 {...fadeInProps(shouldReduceMotion, 0.18)}>Trusted by product leaders</motion.h2>
      <motion.p className="section-lead" {...fadeInProps(shouldReduceMotion, 0.24)}>
        Teams invite us in to accelerate what matters. Here’s what they say about partnering with Aperture Labs—and who
        else is taking notice.
      </motion.p>
      <div className="testimonial-grid">
        <div className="testimonial-stack">
          {testimonials.map((testimonial, index) => (
            <motion.blockquote
              key={testimonial.name}
              className="testimonial-card"
              initial={shouldReduceMotion ? { opacity: 1, y: 0 } : { opacity: 0, y: 32 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.6 }}
              transition={{ ...baseTransition, delay: 0.26 + index * 0.08 }}
            >
              <p className="testimonial-quote">{testimonial.quote}</p>
              <cite className="testimonial-source">
                <span>{testimonial.name}</span>
                <span>{testimonial.role}</span>
              </cite>
            </motion.blockquote>
          ))}
        </div>
        <motion.div
          className="press-grid"
          initial={shouldReduceMotion ? { opacity: 1, y: 0 } : { opacity: 0, y: 32 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.6 }}
          transition={{ ...baseTransition, delay: 0.3 }}
        >
          {pressMentions.map((press) => (
            <div key={press.outlet} className="press-badge" aria-label={`${press.outlet} press highlight`}>
              <div>{press.outlet}</div>
              <small>{press.highlight}</small>
            </div>
          ))}
        </motion.div>
      </div>
    </motion.section>
  );
}

function CallToActionSection({ shouldReduceMotion }: { shouldReduceMotion: boolean }) {
  return (
    <motion.section className="impact-section impact-cta" {...fadeInProps(shouldReduceMotion, 0.16)}>
      <div className="cta-card">
        <motion.h2 {...fadeInProps(shouldReduceMotion, 0.2)}>
          Ready to create measurable impact?
        </motion.h2>
        <motion.p {...fadeInProps(shouldReduceMotion, 0.26)}>
          Let’s map the outcomes that matter to your business, assemble the right product squad, and ship a roadmap your
          teams can rally around.
        </motion.p>
        <motion.div className="cta-actions" {...fadeInProps(shouldReduceMotion, 0.32)}>
          <Link href="/contact" className="primary-btn">
            Connect with sales
          </Link>
          <Link href="/workshop" className="secondary-btn">
            Book a discovery workshop
          </Link>
        </motion.div>
      </div>
    </motion.section>
  );
}
