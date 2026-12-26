import { UniversityModule } from '../../core/engine.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

/**
 * Nelson Mandela University calculates an Applicant Score (AS) out of 600:
 * the sum of actual percentages for the best 6 subjects excluding Life Orientation.
 */
export function calculateNmuAs(userMarks) {
    if (!Array.isArray(userMarks) || userMarks.length === 0) return 0;
    const qualifying = userMarks
        .filter(m => m && !/life orientation/i.test(m.subject || '') && !Number.isNaN(Number(m.percentage)))
        .map(m => Number(m.percentage))
        .sort((a, b) => b - a)
        .slice(0, 6);
    return qualifying.reduce((sum, pct) => sum + pct, 0);
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        const asScore = calculateNmuAs(userMarks);
        // Evaluate subject requirements using shared calculator with a neutral APS pass, then check AS
        const result = calculateStandardLikelihood(
            { ...course, aps: '' },
            userMarks,
            99,
            userFps,
            this.helperData
        );
        const requiredAs = parseInt(course.aps, 10);
        if (!Number.isNaN(requiredAs) && requiredAs > 0) {
            const passedAs = asScore >= requiredAs;
            const breakdown = Array.isArray(result.breakdown) ? [...result.breakdown] : [];
            breakdown.push({
                requirement: 'Applicant Score (AS, best 6 non-LO subjects)',
                requiredMark: String(requiredAs),
                userSubject: 'Total AS',
                userMark: String(asScore),
                status: passedAs ? 'Pass' : 'Fail'
            });
            if (!passedAs) {
                return {
                    ...result,
                    status: 'ineligible',
                    likelihood: 0,
                    reason: `Your Applicant Score (AS) is ${asScore}, which is below the minimum required AS of ${requiredAs}.`,
                    breakdown
                };
            }
            return {
                ...result,
                reason: result.likelihood > 0
                    ? `Applicant Score (AS): ${asScore} / required ${requiredAs}. ${result.reason || ''}`.trim()
                    : result.reason,
                breakdown
            };
        }
        return result;
    }
}
