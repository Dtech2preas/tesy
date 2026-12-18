import { UniversityModule } from '../../core/engine.js';
import { checkSubjectMatch, getMinForRequirement } from '../../core/engine_utils.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

const englishOrAfrikaans = /^(english|afrikaans)(?: (?:home|first additional) language)?$/i;
const recognisedLanguage = /^(english|afrikaans|isiNdebele|isiXhosa|isiZulu|Sepedi|Sesotho|Setswana|siSwati|Tshivenda|XiTsonga|South African Sign Language) (home|first additional) language$/i;
const averageExclusions = /^(lo|life orientation|advanced mathematics.*|advanced programme mathematics.*|ap mathematics.*|mathematics 3.*|further studies mathematics.*)$/i;

function matchesSubject(subject, mark, helperData) {
    const name = mark.subject.trim().toLowerCase();
    const language = recognisedLanguage.exec(name);
    if (subject === 'Recognised languages') return !!language;
    if (subject === 'Home Language') return language?.[2] === 'home';
    if (subject === 'First Additional Language') return language?.[2] === 'first additional';
    if (subject === 'Home Language other than English') return language?.[2] === 'home' && language[1] !== 'english';
    if (subject === 'Another South African Home or First Additional Language') {
        return !!language && !englishOrAfrikaans.test(name);
    }
    // Home, first additional and second additional marks are not interchangeable.
    if (subject.endsWith(' Language')) return name === subject.toLowerCase();
    return name === subject.toLowerCase() || !!checkSubjectMatch(subject, [mark], helperData);
}

function averageSubjects(marks, method, helperData) {
    const mandatory = method === 'engineering'
        ? ['Mathematics', 'Physical Sciences'].map(subject => marks.find(mark => matchesSubject(subject, mark, helperData)))
        : [marks.find(mark => englishOrAfrikaans.test(mark.subject.trim()))];
    if (mandatory.some(mark => !mark)) return [];
    return [...mandatory, ...marks.filter(mark => !mandatory.includes(mark))].slice(0, 6);
}

function calculatePublishedRequirements(course, userMarks, userAps, userFps, helperData) {
    const breakdown = [];
    if (course.manual_review) {
        return { likelihood: 0, status: 'manual-review', reason: course.manual_review, breakdown };
    }

    const seenSubjects = new Set();
    const marks = userMarks.slice().sort((a, b) => b.percentage - a.percentage).filter(mark => {
        const name = mark.subject.trim().toLowerCase();
        if (averageExclusions.test(name) || seenSubjects.has(name)) return false;
        seenSubjects.add(name);
        return true;
    });
    const describe = entry => (Array.isArray(entry) ? entry : [entry]).map(requirement => {
        const minimum = getMinForRequirement(requirement);
        const upper = requirement.below_percentage;
        return `${requirement.subject} ${minimum}%${upper === undefined ? '' : ` to below ${upper}%`}`;
    }).join(' OR ');
    const passingMark = entry => (Array.isArray(entry) ? entry : [entry]).map(requirement =>
        marks.find(mark => matchesSubject(requirement.subject, mark, helperData) &&
            mark.percentage >= getMinForRequirement(requirement) &&
            (requirement.below_percentage === undefined || mark.percentage < requirement.below_percentage))
    ).find(Boolean);

    for (const entry of course.required_subjects) {
        const match = passingMark(entry);
        breakdown.push({ requirement: describe(entry), requiredMark: 'See minimum', userSubject: match?.subject || 'None',
            userMark: match ? `${match.percentage}%` : '—', status: match ? 'Pass' : 'Fail' });
    }
    if (course.requirement_routes) {
        const route = course.requirement_routes.find(option => option.subjects.every(passingMark));
        breakdown.push({ requirement: 'One complete admission route',
            requiredMark: course.requirement_routes.map(option => option.label).join(' OR '),
            userSubject: route?.label || 'No route met', userMark: '—', status: route ? 'Pass' : 'Fail' });
    }
    if (course.min_subjects) {
        const { count, percentage, subjects } = course.min_subjects;
        const passed = marks.filter(mark => mark.percentage >= percentage &&
            (!subjects || subjects.some(subject => matchesSubject(subject, mark, helperData)))).length;
        breakdown.push({ requirement: `${count} ${subjects ? 'designated' : 'qualifying'} school subjects`, requiredMark: `${percentage}% each`,
            userSubject: 'Matching subjects', userMark: passed, status: passed >= count ? 'Pass' : 'Fail' });
    }

    let averageMarks = marks;
    if (course.nsc_average !== undefined) {
        averageMarks = averageSubjects(marks, course.average_method, helperData);
        const average = averageMarks.reduce((sum, mark) => sum + mark.percentage, 0) / 6;
        const below = course.nsc_average_below;
        const passes = averageMarks.length === 6 && average >= course.nsc_average && (below === undefined || average < below);
        breakdown.push({ requirement: 'NSC average excluding Life Orientation',
            requiredMark: `${course.nsc_average}%${below === undefined ? '' : ` to below ${below}%`}`,
            userSubject: 'Six qualifying subjects', userMark: averageMarks.length === 6 ? `${average.toFixed(2)}%` : 'Incomplete',
            status: passes ? 'Pass' : 'Fail' });
    }
    if (breakdown.some(row => row.status === 'Fail')) {
        return { likelihood: 0, status: 'ineligible', reason: 'One or more published Stellenbosch academic requirements were not met.', breakdown };
    }
    const estimate = calculateStandardLikelihood({ aps: course.nsc_average }, averageMarks, userAps, userFps, helperData);
    return { ...estimate, reason: 'Meets the published marks checked here. Stellenbosch applies additional admission and selection criteria.', breakdown };
}

export default class extends UniversityModule {
    constructor(uniId) {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        if (course.source_url) {
            return calculatePublishedRequirements(course, userMarks, userAps, userFps, this.helperData);
        }
        const garbagePhrases = [
            "and comply with", "combination", "interview", "portfolio",
            "audition", "selection considers", "economic status", "motivational letter",
            "a limited number of applicants", "see additional requirements",
            "if you wish to take", "in the main instrument", "interfaculty programme",
            "students are selected", "base requirements:", "place for", "places in the programme",
            "information is available", "a national senior certificate", "you must have a diploma",
            "necessary qualifications", "extended curriculum programmes", "admission and selection",
            "applicants are also subject to selection", "selection mark", "limited spaces are available",
            "year mathematics and physics)", "applicants from the designated", "economic categories",
            "second bachelor's degree", "available as ecps", "extra year of study"
        ];

        const isValidReq = (req) => {
            if (!req || !req.subject) return false;
            const s = req.subject.toLowerCase();
            if (garbagePhrases.some(phrase => s.includes(phrase))) return false;
            if (s.includes("(if you take") || s.includes("(if you choose")) return false;
            return true;
        };

        let cleanedSubjects = [];
        for (let entry of course.required_subjects || []) {
            if (Array.isArray(entry)) {
                const validGroup = entry.filter(isValidReq);
                if (validGroup.length === 1) cleanedSubjects.push(validGroup[0]);
                else if (validGroup.length > 1) cleanedSubjects.push(validGroup);
            } else if (isValidReq(entry)) {
                cleanedSubjects.push(entry);
            }
        }

        const cleanCourse = { ...course, required_subjects: cleanedSubjects };
        return calculateStandardLikelihood(cleanCourse, userMarks, userAps, userFps, this.helperData);
    }
}
