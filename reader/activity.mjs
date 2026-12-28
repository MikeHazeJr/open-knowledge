// Optional M4 adapter. A failed or absent enhancement cannot remove the
// reader's own text, term controls, table, links or keyboard navigation.
export function attachActivity(host, container, page, {catalog, view, go, lang, frame}) {
  const skill = view.read(page.details.objective);
  const projectId = (catalog.usedBy.get(page.id) || []).find(id => id.startsWith('project:'));
  const project = projectId ? view.read(projectId) : undefined;
  const inputs = structuredClone({page, locale: lang, skill, project});
  function onNavigate(target, {returnTo} = {}) {
    const link = view.read(target);
    const source = view.read(returnTo || page.target);
    // The optional project card also contains terms. Verify the precise
    // occurrence and destination against this mount's two source records.
    const term = (source.id === page.id || source.id === projectId) && source.levels[0]?.body.some(
      run => run.returnTo === source.target && run.target === link.target);
    if (frame) frame.activityFocus = term ? source.target : page.target;
    go(link.target, term ? {returnTo: source.target} : {origin: {id: page.target}});
  }
  const component = host(container, {...inputs, onNavigate});
  return () => {
    try { component?.destroy?.(); }
    catch { /* a failed optional cleanup must not block navigation */ }
    container.replaceChildren();
  };
}
