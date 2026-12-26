import { UniversityModule } from '../../core/engine.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

function mutPoints(pct) {
    if (pct >= 90) return 8;
    if (pct >= 80) return 7;
    if (pct >= 70) return 6;
    if (pct >= 60) return 5;
    if (pct >= 50) return 4;
    if (pct >= 40) return 3;
    return 0;
}

/**
 * MUT uses an expanded 3–8 point scale (90–100% = 8 down to 40–49% = 3), excluding LO.
 */
export function calculateMutAps(userMarks) {
    if (!Array.isArray(userMarks) || userMarks.length === 0) return 0;
    return userMarks
        .filter(m => m && !/^(life orientation|lo)$/i.test((m.subject || '').trim()) && !Number.isNaN(Number(m.percentage)))
        .map(m => mutPoints(Number(m.percentage)))
        .sort((a, b) => b - a)
        .slice(0, 6)
        .reduce((sum, pts) => sum + pts, 0);
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        const aps = userMarks?.length ? calculateMutAps(userMarks) : userAps;
        return calculateStandardLikelihood(course, userMarks, aps, userFps, this.helperData);
    }
}
