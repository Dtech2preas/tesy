import { UniversityModule } from '../../core/engine.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

function getWitsSubjectPoints(pct) {
    if (pct >= 90) return 8;
    if (pct >= 80) return 7;
    if (pct >= 70) return 6;
    if (pct >= 60) return 5;
    if (pct >= 50) return 4;
    if (pct >= 40) return 3;
    return 0;
}

function getWitsLoPoints(pct) {
    if (pct >= 90) return 4;
    if (pct >= 80) return 3;
    if (pct >= 70) return 2;
    if (pct >= 60) return 1;
    return 0;
}

function calculateWitsAps(userMarks) {
    if (!Array.isArray(userMarks) || userMarks.length === 0) return 0;

    let loPoints = 0;
    const nonLoMarks = [];
    let hasMathBonus = false;
    let hasEnglishBonus = false;

    for (const mark of userMarks) {
        const s = (mark.subject || '').toLowerCase().trim();
        const pct = Number(mark.percentage) || 0;

        if (s === 'life orientation' || s === 'lo') {
            loPoints = Math.max(loPoints, getWitsLoPoints(pct));
            continue;
        }

        nonLoMarks.push(pct);

        if ((s === 'mathematics' || s === 'maths' || s === 'technical mathematics') && pct >= 60) {
            hasMathBonus = true;
        }
        if (s.includes('english') && pct >= 60) {
            hasEnglishBonus = true;
        }
    }

    nonLoMarks.sort((a, b) => b - a);
    const topSixPoints = nonLoMarks
        .slice(0, 6)
        .reduce((sum, pct) => sum + getWitsSubjectPoints(pct), 0);

    return topSixPoints + loPoints + (hasMathBonus ? 2 : 0) + (hasEnglishBonus ? 2 : 0);
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        const witsAps = (userMarks && userMarks.length > 0)
            ? calculateWitsAps(userMarks)
            : userAps;
        return calculateStandardLikelihood(course, userMarks, witsAps, userFps, this.helperData);
    }
}
