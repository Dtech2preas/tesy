import { UniversityModule } from '../../core/engine.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

/**
 * Rhodes University calculates APS by dividing each of the best 6 non-LO
 * subject percentages by 10 and summing them (max 60 points).
 */
export function calculateRuAps(userMarks) {
    if (!Array.isArray(userMarks) || userMarks.length === 0) return 0;
    const qualifying = userMarks
        .filter(m => m && !/^(life orientation|lo)$/i.test((m.subject || '').trim()) && !Number.isNaN(Number(m.percentage)))
        .map(m => Number(m.percentage) / 10)
        .sort((a, b) => b - a)
        .slice(0, 6);
    return Math.round(qualifying.reduce((sum, pts) => sum + pts, 0) * 10) / 10;
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        const ruAps = calculateRuAps(userMarks);
        const result = calculateStandardLikelihood(
            { ...course, aps: '' },
            userMarks,
            99,
            userFps,
            this.helperData
        );
        if (result.status === 'manual-review') return result;

        const requiredAps = parseFloat(course.aps);
        if (!Number.isNaN(requiredAps) && requiredAps > 0) {
            const passed = ruAps >= requiredAps;
            const breakdown = Array.isArray(result.breakdown) ? [...result.breakdown] : [];
            breakdown.push({
                requirement: 'Rhodes APS (best 6 non-LO ÷ 10)',
                requiredMark: String(requiredAps),
                userSubject: 'Total Rhodes APS',
                userMark: String(ruAps),
                status: passed ? 'Pass' : 'Fail'
            });
            if (!passed) {
                return {
                    ...result,
                    status: 'ineligible',
                    likelihood: 0,
                    reason: `Your Rhodes APS is ${ruAps}, below the minimum ${requiredAps}.`,
                    breakdown
                };
            }
            const diff = ruAps - requiredAps;
            const likelihood = Math.min(100, Math.max(55, Math.round(55 + (diff / 15) * 45)));
            return {
                ...result,
                likelihood: result.status === 'ineligible' ? 0 : likelihood,
                reason: result.status === 'ineligible'
                    ? result.reason
                    : `Rhodes APS: ${ruAps} / min ${requiredAps}. ${result.reason || ''}`.trim(),
                breakdown
            };
        }
        return result;
    }
}
