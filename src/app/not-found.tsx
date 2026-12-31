import Link from 'next/link'; import { Mark } from '@/components/bits';
export const metadata = { title: 'Not on the chart' };
export default function NotFound() { return <div className="page"><Link href="/" className="mini"><Mark />Marisande</Link><h1>That is not on the chart</h1><p>The cabin, deck or plan in this address does not exist. It may have been typed wrong, or the plan was saved on another copy of the site.</p><p><Link className="btn" href="/">Back to the ship</Link></p></div>; }
