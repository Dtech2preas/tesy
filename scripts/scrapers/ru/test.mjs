import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Ru, { calculateRuAps } from '../../../universities/ru/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/ru/data.json')).flat();
const ru = new Ru('ru');
ru.helperData = readJson('../../../core/helper.json');

test('Rhodes APS divides top 6 non-LO percentages by 10 (max 60)', () => {
    const marks = [
        { subject: 'Life Orientation', percentage: 100 },
        { subject: 'English Home Language', percentage: 75 },
        { subject: 'Mathematics', percentage: 80 },
        { subject: 'Physical Sciences', percentage: 70 },
        { subject: 'Life Sciences', percentage: 65 },
        { subject: 'Geography', percentage: 60 },
        { subject: 'Accounting', percentage: 50 },
        { subject: 'History', percentage: 40 },
    ];
    // (80+75+70+65+60+50)/10 = 40
    assert.equal(calculateRuAps(marks), 40);
});

test('Rhodes BSc enforces Rhodes APS 39 and Maths/Science requirements', () => {
    const bsc = courses.find(c => /Bachelor of Science/i.test(c.course_name));
    assert.ok(bsc);
    const pass = ru.calculateEligibility(bsc, [
        { subject: 'English Home Language', percentage: 75 },
        { subject: 'Mathematics', percentage: 70 },
        { subject: 'Physical Sciences', percentage: 70 },
        { subject: 'Life Sciences', percentage: 65 },
        { subject: 'Geography', percentage: 65 },
        { subject: 'Accounting', percentage: 60 },
    ], 35, 405);
    assert.equal(pass.status, 'eligible');
    const apsRow = pass.breakdown.find(r => /Rhodes APS/i.test(r.requirement || ''));
    assert.equal(apsRow.userMark, '40.5');
    assert.equal(apsRow.status, 'Pass');
});
