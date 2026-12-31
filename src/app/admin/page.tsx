import { Admin } from '@/components/Admin'; import { adminProblem, isAdmin } from '@/lib/server/auth';
export const metadata = { title: 'Bridge office', robots: { index: false, follow: false } }; export const dynamic = 'force-dynamic';
export default async function Page() { const problem = adminProblem(); return <Admin problem={problem} signedIn={!problem && await isAdmin()} />; }
