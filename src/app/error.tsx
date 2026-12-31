'use client';
export default function Err({ reset }: { error: Error; reset: () => void }) { return <div className="page"><h1>Something broke on this page</h1><p>Your plan is kept in this browser. Try again; if it happens twice, reload the page.</p><p><button type="button" className="btn" onClick={reset}>Try again</button></p></div>; }
