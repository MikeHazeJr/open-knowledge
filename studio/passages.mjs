// Public, pre-resolved Reader pages only. This local lookup never consults
// storage, sends queries to a reader or substitutes a similar title.
import { hasText, isTarget } from './learner.mjs';

export function indexPassages(pages) {
  const byTarget = new Map();
  for (const page of pages) {
    byTarget.set(page.id, { target: page.id, page });
    for (const level of page.levels) {
      byTarget.set(level.target, { target: level.target, page, level });
      for (const run of level.body) {
        if (run.returnTo) byTarget.set(run.returnTo, { target: run.returnTo, page, level, term: run });
      }
    }
  }
  return byTarget;
}

// A host gets a narrow capability, never a learner snapshot or draft.
// Send "visit" only after the reader has successfully opened a deliberate
// destination. Context changes (including language changes) do not record.
export function connect({ editions, open, context, visit, compose, project }) {
  const lookup = (target, locale) => isTarget(target) && editions.get(locale)?.get(target);
  return {
    passage(request) {
      try {
        const { target, locale, reason = 'context' } = request;
        if (!lookup(target, locale) || !['visit', 'context'].includes(reason)) return false;
        if (reason === 'visit') visit(target);
        context({ target, locale });
        return true;
      } catch {
        return false; // Never propagate a studio failure back into guest reading.
      }
    },
    requestOpen(target, locale) {
      try {
        return !!lookup(target, locale) && open({ target, locale }) !== false;
      } catch {
        return false;
      }
    },
    onProject(target, source, locale) {
      try {
        const { returnTo } = source;
        const item = lookup(target, locale);
        const origin = lookup(returnTo, locale);
        if (!item || !target.startsWith('project:') || !origin
          || !item.page.details.uses?.includes(origin.page.id)) return false;
        return project({ target, returnTo, locale }) !== false;
      } catch {
        return false;
      }
    },
    offer(request) {
      try {
        const { target, activity, locale } = request;
        const skill = lookup(target, locale);
        const criterion = skill?.page.details.criterion;
        if (!skill || !target.startsWith('skill:') || !hasText(criterion?.text)
          || !['explain', 'apply', 'create'].includes(activity)) return false;
        // Use the local criterion, never a score, answer or supplied evidence.
        return compose({ target, activity, locale, criterion }) !== false;
      } catch {
        return false;
      }
    },
  };
}
