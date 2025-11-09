import type { Metadata } from 'next';
import ImpactPage from '@/components/impact/ImpactPage';

export const metadata: Metadata = {
  title: 'Impact',
  description:
    'Discover the measurable outcomes Aperture Labs delivers for high-growth teams across industries.'
};

export default function Impact() {
  return <ImpactPage />;
}
