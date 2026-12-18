import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Univen, { calculateUnivenAps } from '../../../universities/univen/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/univen/data.json')).flat();
const univen = new Univen('univen');
univen.helperData = readJson('../../../core/helper.json');
const mark = (subject, percentage) => ({ subject, percentage });
const check = (code, marks) => univen.calculateEligibility(courses.find(course => course.course_code === code), marks, 99, 0);

test('UNIVEN APS counts only the seven highest qualifying marks and excludes Life Orientation', () => {
    const marks = [100, 85, 70, 60, 55, 50, 45, 40, 39].map((value, i) => mark(`Subject ${i}`, value));
    assert.equal(calculateUnivenAps([...marks, mark('Life Orientation', 100)]), 46.5);
    assert.equal(calculateUnivenAps([mark('History', 39), mark('English', 40)]), 4);
});

test('Media Studies accepts an African language instead of English, but not Afrikaans', () => {
    const electives = ['Mathematics', 'History', 'Economics', 'Geography', 'Tourism'].map(subject => mark(subject, 65));
    assert.equal(check('HSBAMS', [...electives, mark('Tshivenda Home Language', 50)]).status, 'eligible');
    assert.equal(check('HSBAMS', [...electives, mark('Afrikaans Home Language', 80)]).status, 'ineligible');
});

test('Education science route requires two of the published subjects', () => {
    const marks = ['English Home Language', 'Life Sciences', 'History', 'Geography', 'Economics', 'Tourism'].map(subject => mark(subject, 70));
    assert.equal(check('SEBESP', marks).status, 'ineligible');
    assert.equal(check('SEBESP', [...marks, mark('Mathematics', 50)]).status, 'eligible');
});

test('Conflicting prospectus rows defer to university review', () => {
    assert.equal(check('ESBURP', []).status, 'manual-review');
    assert.equal(check('MNEBSH', []).status, 'manual-review');
});
