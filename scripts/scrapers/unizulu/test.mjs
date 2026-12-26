import assert from 'node:assert/strict';
import { test } from 'node:test';
import { calculateUnizuluAps } from '../../../universities/unizulu/module.js';

test('UNIZULU 8-point APS counts best 6 non-LO subjects', () => {
    const marks = [
        { subject: 'Life Orientation', percentage: 95 },
        { subject: 'English Home Language', percentage: 90 }, // 8
        { subject: 'Mathematics', percentage: 80 },           // 7
        { subject: 'Physical Sciences', percentage: 70 },     // 6
        { subject: 'Life Sciences', percentage: 60 },         // 5
        { subject: 'Geography', percentage: 50 },             // 4
        { subject: 'Accounting', percentage: 40 },            // 3
        { subject: 'History', percentage: 20 },               // 1 (dropped)
    ];
    assert.equal(calculateUnizuluAps(marks), 33);
});
