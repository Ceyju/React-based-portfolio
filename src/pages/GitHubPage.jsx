import PageShell from '../components/PageShell';
import GitlogueReplay from '../components/GitlogueReplay';
import { useGitHubData } from '../hooks/useGitHubData';

export default function GitHubPage() {
  const { data, loading } = useGitHubData();

  return (
    <PageShell eyebrow="SYS.05 // GITHUB" title="PUBLIC TELEMETRY" description="A cinematic code replay and recent activity from the featured public repositories." className="github-page">
      <div className="github-grid">
        <GitlogueReplay />

        <article className="hud-panel commit-panel">
          <span className="panel-label">RECENT COMMIT LOG</span>
          {loading ? <p className="loading-line">Querying public nodes…</p> : data.commits.length ? (
            <div className="commit-list">{data.commits.slice(0, 5).map((commit) => (
              <a key={`${commit.repository}-${commit.sha}`} href={commit.url} target="_blank" rel="noreferrer">
                <span>{commit.repository}</span><strong>{commit.message}</strong><small>{commit.sha} // {new Date(commit.date).toLocaleDateString()}</small>
              </a>
            ))}</div>
          ) : <p className="empty-state">Live commit data is temporarily unavailable. Project links remain operational.</p>}
        </article>

        <article className="hud-panel push-panel">
          <span className="panel-label">PUSH EVENTS</span>
          {data.pushes.length ? data.pushes.slice(0, 4).map((push) => (
            <div className="push-row" key={push.id}><i /><span><strong>{push.repository}</strong><small>{push.ref} // {Number.isInteger(push.count) ? `${push.count} commit${push.count === 1 ? '' : 's'}` : 'commit count unavailable'}</small></span><time>{new Date(push.date).toLocaleDateString()}</time></div>
          )) : <p className="empty-state">No recent featured-repository push events returned.</p>}
          <a className="text-link" href="https://github.com/Ceyju" target="_blank" rel="noreferrer">OPEN FULL GITHUB PROFILE ↗</a>
        </article>
      </div>
    </PageShell>
  );
}
