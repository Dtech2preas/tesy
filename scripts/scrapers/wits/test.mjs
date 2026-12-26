import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Wits from '../../../universities/wits/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/wits/data.json')).flat();
const wits = new Wits('wits');
wits.helperData = readJson('../../../core/helper.json');

test('Wits 8-point APS awards bonus points for Maths/English >= 60% and LO points', () => {
    const marks = [
        { subject: 'English Home Language', percentage: 90 }, // 8 + 2 bonus
        { subject: 'Mathematics', percentage: 80 },           // 7 + 2 bonus
        { subject: 'Physical Sciences', percentage: 70 },     // 6
        { subject: 'Life Sciences', percentage: 60 },         // 5
        { subject: 'Geography', percentage: 50 },             // 4
        { subject: 'Accounting', percentage: 40 },            // 3
        { subject: 'Life Orientation', percentage: 90 },      // 4
    ];
    // Total Wits APS = 8+7+6+5+4+3 + 4(LO) + 2(Maths) + 2(English) = 41
    const sample = courses.find(c => c.aps && parseInt(c.aps, 10) <= 41);
    assert.ok(sample, 'Should find a Wits course with APS <= 41');
    const res = wits.calculateEligibility(sample, marks, 30, 390);
    const apsRow = res.breakdown.find(r => r.requirement === 'APS');
    assert.ok(apsRow, 'APS breakdown row should exist');
    assert.equal(apsRow.userMark, 41);
});

test('Wits Health Sciences without APS still evaluates subject requirements without crashing', () => {
    const mbbch = courses.find(c => /MBBCh/i.test(c.course_name));
    assert.ok(mbbch, 'MBBCh should exist in Wits dataset');
    const res = wits.calculateEligibility(mbbch, [
        { subject: 'English Home Language', percentage: 85 },
        { subject: 'Mathematics', percentage: 85 },
        { subject: 'Life Sciences', percentage: 85 },
        { subject: 'Physical Sciences', percentage: 85 },
    ], 36, 340);
    assert.equal(res.status, 'eligible');
});
