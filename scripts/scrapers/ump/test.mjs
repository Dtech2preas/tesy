import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import UmpModule from '../../../universities/ump/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/ump/data.json')).flat();
const ump = new UmpModule('ump');
ump.helperData = readJson('../../../core/helper.json');

const mark = (subject, percentage = 60) => ({ subject, percentage });
const english = mark('English Home Language');
const afrikaans = mark('Afrikaans First Additional Language');
const calculate = (name, marks, aps) => ump.calculateEligibility(
    courses.find(course => course.course_name === name), marks, aps, 0
);

test('Hospitality selects the cutoff and minimum mark for the applicant’s maths subject', () => {
    const name = 'Diploma in Hospitality Management';
    const run = (subject, pct, aps) => calculate(name, [english, afrikaans, mark(subject, pct)], aps);
    assert.equal(run('Mathematics', 40, 24).status, 'eligible');
    assert.equal(run('Mathematical Literacy', 50, 24).status, 'ineligible');
    assert.equal(run('Mathematical Literacy', 50, 25).status, 'eligible');
    assert.equal(run('Mathematical Literacy', 49, 35).status, 'ineligible');
    assert.equal(run('Technical Mathematics', 80, 35).status, 'ineligible');
});

test('Event Management accepts Technical Mathematics at APS 21 and Level 4', () => {
    const name = 'Higher Certificate in Event Management';
    assert.equal(calculate(name, [english, mark('Technical Mathematics', 50)], 20).status, 'ineligible');
    assert.equal(calculate(name, [english, mark('Technical Mathematics', 50)], 21).status, 'eligible');
});

test('Culinary Arts requires English Home Language and the applicable maths cutoff', () => {
    const name = 'Diploma in Culinary Arts';
    const maths = mark('Mathematical Literacy', 50);
    assert.equal(calculate(name, [english, afrikaans, maths], 27).status, 'eligible');
    assert.equal(calculate(name, [english, afrikaans, maths], 26).status, 'ineligible');
    assert.equal(calculate(name, [mark('English First Additional Language'), afrikaans, maths], 30).status, 'ineligible');
});

test('Entrepreneurship checks the commerce subject minimum', () => {
    const name = 'Diploma in Entrepreneurship';
    const marks = [english, mark('Mathematics', 40)];
    assert.equal(calculate(name, [...marks, mark('Business Studies', 49)], 22).status, 'ineligible');
    assert.equal(calculate(name, [...marks, mark('Business Studies', 50)], 22).status, 'eligible');
});

test('Forestry needs two distinct subjects from its list', () => {
    const name = 'Bachelor of Science in Forestry';
    const marks = [english, mark('Mathematics'), mark('Physical Sciences'), mark('Geography')];
    assert.equal(calculate(name, marks, 32).status, 'ineligible');
    assert.equal(calculate(name, [...marks, mark('Life Sciences')], 32).status, 'eligible');
});

test('Foundation Phase uses half of Life Orientation and the best three electives', () => {
    const marks = [english, afrikaans, mark('Mathematics', 50), mark('Life Orientation', 50),
        mark('Geography', 50), mark('Life Sciences', 50), mark('History', 50), mark('Economics', 30)];
    const result = calculate('Bachelor of Education in Foundation Phase Teaching', marks, 90);
    const aps = result.breakdown.find(row => row.requirement === 'APS with Mathematics');
    assert.equal(aps.userMark, 28);
    assert.equal(aps.requiredMark, 26);
});
