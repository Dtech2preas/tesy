import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Uj from '../../../universities/uj/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/uj/data.json')).flat();
const uj = new Uj('uj');
uj.helperData = readJson('../../../core/helper.json');

test('UJ BCOM (LAW) matches unused Sepedi HL against Additional Language', () => {
    const bcomLaw = courses.find(c => c.course_name === 'BCOM (LAW)');
    assert.ok(bcomLaw, 'BCOM (LAW) should exist in UJ dataset');
    const res = uj.calculateEligibility(bcomLaw, [
        { subject: 'Sepedi Home Language', percentage: 55 },
        { subject: 'English First Additional Language', percentage: 60 },
        { subject: 'Mathematics', percentage: 61 },
        { subject: 'Physical Sciences', percentage: 71 },
        { subject: 'Engineering Graphics and Design', percentage: 67 },
        { subject: 'Civil Technology', percentage: 71 },
    ], 31, 385);
    assert.equal(res.status, 'eligible');
    assert.ok(res.likelihood >= 50 && res.likelihood <= 75, `Expected calibrated score, got ${res.likelihood}`);
    const langRow = res.breakdown.find(r => /Additional Language/i.test(r.requirement || ''));
    assert.ok(langRow);
    assert.equal(langRow.userSubject, 'Sepedi Home Language');
    assert.equal(langRow.status, 'Pass');
});

test('UJ LIFE SCIENCES accepts Mathematics without requiring Mathematical Literacy', () => {
    const lifeSci = courses.find(c => c.course_name === 'LIFE SCIENCES');
    assert.ok(lifeSci, 'LIFE SCIENCES should exist in UJ dataset');
    const res = uj.calculateEligibility(lifeSci, [
        { subject: 'English Home Language', percentage: 85 },
        { subject: 'Mathematics', percentage: 80 },
        { subject: 'Physical Sciences', percentage: 80 },
        { subject: 'Life Sciences', percentage: 85 },
        { subject: 'Geography', percentage: 80 },
        { subject: 'Accounting', percentage: 80 },
    ], 39, 490);
    assert.equal(res.status, 'eligible');
});
