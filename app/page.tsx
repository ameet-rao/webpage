import Link from 'next/link';

export default function HomePage() {
  return (
    <section className="impact-page">
      <div className="impact-inner">
        <div className="impact-section impact-hero">
          <div className="impact-hero-content">
            <span className="impact-hero-eyebrow">Aperture Labs</span>
            <h1 className="impact-hero-title">Building the products that move your business forward.</h1>
            <p className="impact-hero-copy">
              Explore the measurable outcomes we deliver for ambitious teams and learn how we can partner on strategy,
              design, and engineering to unlock your next chapter of growth.
            </p>
            <div className="hero-actions">
              <Link href="/impact" className="primary-btn">
                View our impact
              </Link>
              <Link href="/contact" className="secondary-btn">
                Let&apos;s collaborate
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
