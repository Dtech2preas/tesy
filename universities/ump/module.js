import { UniversityModule } from '../../core/engine.js';
import { checkSubjectMatch, getMinForRequirement } from '../../core/engine_utils.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

const mathsSubjects = ['Mathematics', 'Mathematical Literacy', 'Technical Mathematics'];

function apsLevel({ percentage }) {
    return [80, 70, 60, 50, 40, 30].filter(min => percentage >= min).length + 1;
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        const match = (subject, marks = userMarks) => checkSubjectMatch(subject, marks, this.helperData);
        const fail = (reason, breakdown = []) => ({ likelihood: 0, status: 'ineligible', reason, breakdown });
        const isLanguage = mark => !!match('Additional Language', [mark]);
        const isLifeOrientation = mark => /^(life orientation|lo)$/i.test(mark.subject);
        const isMaths = mark => mathsSubjects.some(subject => match(subject, [mark]));
        const contentMarks = userMarks.filter(mark => !isLanguage(mark) && !isLifeOrientation(mark) && !isMaths(mark));
        const mathRoutes = Object.entries(course.aps_by_subject || {});
        const route = mathRoutes.find(([subject]) => match(subject));

        if (mathRoutes.length && !route) {
            const requirement = mathRoutes.map(([subject]) => subject).join(' OR ');
            return fail(`Missing required maths subject: ${requirement}`, [
                { requirement, requiredMark: 'Subject required', userSubject: 'None', userMark: '—', status: 'Fail' }
            ]);
        }

        const requiredSubjects = (course.required_subjects || []).map(req => {
            if (!Array.isArray(req) || !req.every(option => mathsSubjects.includes(option.subject))) return req;
            const selected = route ? req.find(option => option.subject === route[0]) :
                req.filter(option => match(option.subject)).sort((a, b) =>
                    (match(b.subject).percentage - getMinForRequirement(b)) -
                    (match(a.subject).percentage - getMinForRequirement(a)))[0];
            return selected || req;
        });

        const englishHome = requiredSubjects.find(req => req.subject === 'English Home Language');
        if (englishHome) {
            const mark = userMarks.find(mark => /^(english home language|engl hl)$/i.test(mark.subject.trim()));
            const minimum = getMinForRequirement(englishHome);
            if (!mark || mark.percentage < minimum) {
                return fail(`English Home Language at ${minimum}% or higher is required.`, [{
                    requirement: englishHome.subject, requiredMark: `${minimum}%`,
                    userSubject: mark?.subject || 'None', userMark: mark ? `${mark.percentage}%` : '—', status: 'Fail'
                }]);
            }
        }

        if (course.aps_method === 'foundation_phase') {
            const languages = userMarks.filter(isLanguage).map(apsLevel).sort((a, b) => b - a).slice(0, 2);
            const maths = match(route[0]);
            const lo = userMarks.find(isLifeOrientation);
            const electives = contentMarks.map(apsLevel).sort((a, b) => b - a).slice(0, 3);
            if (languages.length < 2 || !lo || electives.length < 3) {
                const requirement = 'Two languages, maths, Life Orientation and three electives';
                return fail(`Add all seven prescribed subjects before calculating Foundation Phase APS.`, [
                    { requirement, requiredMark: '7 subjects', userSubject: 'Incomplete profile', userMark: '—', status: 'Fail' }
                ]);
            }
            userAps = [...languages, ...electives].reduce((total, level) => total + level, apsLevel(maths) + apsLevel(lo) / 2);
        }

        const result = calculateStandardLikelihood(
            { ...course, aps: route ? route[1] : course.aps, required_subjects: requiredSubjects },
            userMarks, userAps, userFps, this.helperData
        );
        if (route) {
            const apsCheck = result.breakdown.find(row => row.requirement === 'APS');
            if (apsCheck) apsCheck.requirement = `APS with ${route[0]}`;
        }

        const choices = course.subject_choices;
        if (choices) {
            const marks = choices.subjects ? [...new Set(choices.subjects.map(subject => match(subject)).filter(Boolean))] : contentMarks;
            const passed = marks.filter(mark => mark.percentage >= choices.percentage);
            const options = choices.subjects ? choices.subjects.join(', ') : 'additional content subjects';
            const requirement = choices.subjects ? `${choices.count} of: ${options}` : `${choices.count} ${options}`;
            result.breakdown.push({
                requirement, requiredMark: `${choices.percentage}% each`,
                userSubject: passed.map(mark => mark.subject).join(', ') || 'None',
                userMark: `${passed.length}/${choices.count}`, status: passed.length >= choices.count ? 'Pass' : 'Fail'
            });
            if (passed.length < choices.count && result.status !== 'ineligible') {
                return fail(`Required subjects not met: ${requirement}`, result.breakdown);
            }
        }
        if (result.status !== 'ineligible' && result.breakdown.some(row => row.status !== 'Pass')) {
            return fail(`Below a published minimum for ${course.course_name}.`, result.breakdown);
        }
        return result;
    }
}
