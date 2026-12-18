import { UniversityModule } from '../../core/engine.js';
import { checkSubjectMatch, getMinForRequirement } from '../../core/engine_utils.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

const africanLanguage = /\b(isiNdebele|isiXhosa|isiZulu|Sepedi|Sesotho|Setswana|siSwati|Tshivenda|XiTsonga)\b/i;

export function calculateUnivenAps(marks) {
    // The prospectus awards percentage / 10 from 40% upwards, excluding LO.
    const tenths = marks.filter(mark => !/^(life orientation|lo)$/i.test(mark.subject.trim()) && mark.percentage >= 40)
        .map(mark => mark.percentage).sort((a, b) => b - a).slice(0, 7);
    return tenths.reduce((total, percentage) => total + percentage, 0) / 10;
}

export default class extends UniversityModule {
    calculateEligibility(course, userMarks, _userAps, userFps) {
        const aps = calculateUnivenAps(userMarks);
        const breakdown = [];
        const fail = reason => ({ likelihood: 0, status: 'ineligible', reason, breakdown });
        if (course.manual_review) {
            return { likelihood: 0, status: 'manual-review', reason: course.manual_review, breakdown };
        }

        const matches = (subject, mark) => subject === 'African Language'
            ? africanLanguage.test(mark.subject)
            : !!checkSubjectMatch(subject, [mark], this.helperData);
        const marks = userMarks.filter(mark => !/^(life orientation|lo)$/i.test(mark.subject.trim()));
        for (const entry of course.required_subjects || []) {
            const options = Array.isArray(entry) ? entry : [entry];
            const passingMark = marks.find(mark => options.some(option =>
                matches(option.subject, mark) && mark.percentage >= getMinForRequirement(option)));
            breakdown.push({
                requirement: options.map(option => option.subject).join(' OR '),
                requiredMark: options.map(option => `${getMinForRequirement(option)}%`).join(' OR '),
                userSubject: passingMark?.subject || 'No passing subject',
                userMark: passingMark ? `${passingMark.percentage}%` : '—',
                status: passingMark ? 'Pass' : 'Fail'
            });
        }
        for (const { count, subjects, percentage } of course.subject_choices || []) {
            const passed = new Set(marks.filter(mark => mark.percentage >= percentage &&
                (subjects ? subjects.some(subject => matches(subject, mark)) :
                    course.course_code !== 'MSBBAD' || !matches('English', mark))).map(mark => mark.subject));
            breakdown.push({
                requirement: `${count} ${subjects ? `of ${subjects.join(', ')}` : 'recognised subjects'}`,
                requiredMark: `${percentage}% each`, userSubject: [...passed].join(', ') || 'None',
                userMark: `${passed.size}/${count}`, status: passed.size >= count ? 'Pass' : 'Fail'
            });
        }
        if (course.aps !== undefined) {
            const passes = aps >= Number(course.aps) && (course.max_aps === undefined || aps <= course.max_aps);
            breakdown.push({
                requirement: 'UNIVEN APS', requiredMark: course.aps_range || course.aps,
                userSubject: 'Total APS', userMark: aps.toFixed(1), status: passes ? 'Pass' : 'Fail'
            });
        }
        if (breakdown.some(row => row.status === 'Fail')) {
            return fail('One or more published UNIVEN subject or APS requirements were not met.');
        }
        const result = calculateStandardLikelihood({ ...course, required_subjects: [] }, userMarks, aps, userFps, this.helperData);
        return { ...result, breakdown };
    }
}
