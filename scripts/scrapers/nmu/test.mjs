import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Nmu, { calculateNmuAs } from '../../../universities/nmu/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/nmu/data.json')).flat();
const nmu = new Nmu('nmu');
nmu.helperData = readJson('../../../core/helper.json');

test('NMU AS sums the best 6 non-LO subject percentages out of 600', () => {
    const marks = [
        { subject: 'Life Orientation', percentage: 100 },
        { subject: 'English Home Language', percentage: 70 },
        { subject: 'Mathematics', percentage: 80 },
        { subject: 'Physical Sciences', percentage: 75 },
        { subject: 'Life Sciences', percentage: 65 },
        { subject: 'Geography', percentage: 60 },
        { subject: 'Accounting', percentage: 50 },
        { subject: 'History', percentage: 40 },
    ];
    // Best 6 non-LO: 80 + 75 + 70 + 65 + 60 + 50 = 400
    assert.equal(calculateNmuAs(marks), 400);
});

test('NMU breakdown row uses modal table keys and Pass/Fail status', () => {
    const accounting = courses.find(c => c.course_name === 'BCom (Accounting)');
    assert.ok(accounting, 'BCom (Accounting) should exist in NMU dataset');
    const pass = nmu.calculateEligibility(accounting, [
        { subject: 'English Home Language', percentage: 70 },
        { subject: 'Mathematics', percentage: 75 },
        { subject: 'Physical Sciences', percentage: 72 },
        { subject: 'Life Sciences', percentage: 68 },
        { subject: 'Geography', percentage: 65 },
        { subject: 'Accounting', percentage: 70 },
    ], 35, 420);
    const asRow = pass.breakdown.find(r => /Applicant Score/i.test(r.requirement || ''));
    assert.ok(asRow, 'AS row should use requirement key');
    assert.equal(asRow.status, 'Pass');
    assert.equal(asRow.userSubject, 'Total AS');
    assert.equal(asRow.userMark, '420');
    assert.ok(asRow.requiredMark);
});
