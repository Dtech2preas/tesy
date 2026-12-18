import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Stellenbosch from '../../../universities/stellenbosch/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/stellenbosch/data.json')).flat();
const university = new Stellenbosch('stellenbosch');
university.helperData = readJson('../../../core/helper.json');
const check = (name, marks) => university.calculateEligibility(
    courses.find(course => course.course_name === name),
    Object.entries(marks).map(([subject, percentage]) => ({ subject, percentage })), 0, 0
);

const strongMarks = {
    'English Home Language': 88, 'Afrikaans First Additional Language': 85,
    Mathematics: 85, Accounting: 89, 'Physical Sciences': 85, Geography: 90
};

test('BAccLLB accepts either complete mathematics route and enforces language levels', () => {
    const course = 'BAccLLB';
    assert.equal(check(course, { ...strongMarks, Mathematics: 70, Accounting: 69, History: 90 }).status, 'eligible');
    assert.equal(check(course, { ...strongMarks, Mathematics: 60, Accounting: 70, History: 90 }).status, 'eligible');
    assert.equal(check(course, { ...strongMarks, Mathematics: 69, Accounting: 69, History: 90 }).status, 'ineligible');
    const { 'English Home Language': english, ...otherMarks } = strongMarks;
    assert.equal(check(course, { ...otherMarks, 'English First Additional Language': 69, 'Afrikaans First Additional Language': 69 }).status, 'ineligible');
    assert.equal(check(course, { ...otherMarks, 'English First Additional Language': 70, 'Afrikaans First Additional Language': 69 }).status, 'eligible');
});

test('agricultural ECPs enforce the exact paired ranges', () => {
    const course = 'BAgric in Agribusiness Management (Extended Curriculum Programme)';
    assert.equal(check(course, { ...strongMarks, Mathematics: 59, 'Physical Sciences': 50 }).status, 'eligible');
    assert.equal(check(course, { ...strongMarks, Mathematics: 60, 'Physical Sciences': 49 }).status, 'eligible');
    assert.equal(check(course, { ...strongMarks, Mathematics: 59, 'Physical Sciences': 49 }).status, 'ineligible');
    assert.equal(check(course, { ...strongMarks, Mathematics: 60, 'Physical Sciences': 50 }).status, 'ineligible');
});

test('engineering ECP uses Maths and Physical Sciences in its average and checks SAL separately', () => {
    const course = 'BEng (Civil) (Extended Curriculum Programme)';
    const marks = { 'English First Additional Language': 50, 'Afrikaans Second Additional Language': 60,
        Mathematics: 60, 'Physical Sciences': 50, Accounting: 65, Geography: 65, History: 65, 'Life Sciences': 60 };
    const result = check(course, marks);
    assert.equal(result.status, 'eligible');
    assert.equal(result.breakdown.at(-1).userMark, '60.83%');
    const { 'Afrikaans Second Additional Language': afrikaans, ...otherMarks } = marks;
    assert.equal(check(course, { ...otherMarks, 'Afrikaans First Additional Language': afrikaans }).status, 'ineligible');
});

test('the general NSC average keeps English/Afrikaans and omits excluded subjects', () => {
    const result = check('BTh (Bachelor of Theology) (Extended Curriculum Programme)', {
        'English Home Language': 40, Mathematics: 63, Accounting: 62, Geography: 61, History: 60,
        'Life Sciences': 59, Economics: 58, 'Life Orientation': 100, 'Mathematics 3': 100
    });
    assert.equal(result.status, 'eligible');
    assert.equal(result.breakdown.at(-1).userMark, '57.50%');
    const exactUpper = Object.fromEntries(Object.keys(strongMarks).map(subject => [subject, 60]));
    assert.equal(check('BTh (Bachelor of Theology) (Extended Curriculum Programme)', exactUpper).status, 'ineligible');
});

test('arts degrees enforce the designated subject count and discretionary entries get manual review', () => {
    const marks = { 'English Home Language': 85, 'Afrikaans First Additional Language': 85, History: 85,
        Tourism: 85, 'Computer Applications Technology': 85, 'Technical Mathematics': 85 };
    assert.equal(check('BA in Humanities', marks).status, 'ineligible');
    assert.equal(check('BA in Humanities', { ...marks, Geography: 85 }).status, 'eligible');
    assert.equal(check('BA in Humanities (Extended Curriculum Programme)', strongMarks).status, 'manual-review');
    assert.equal(check("LLB (two-year) (Second bachelor's degree)", strongMarks).status, 'manual-review');
});
