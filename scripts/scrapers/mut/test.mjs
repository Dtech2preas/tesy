import assert from 'node:assert/strict';
import { test } from 'node:test';
import { calculateMutAps } from '../../../universities/mut/module.js';

test('MUT 3-8 point APS scores 90%=8 down to 40%=3 and drops below 40%', () => {
    const marks = [
        { subject: 'Life Orientation', percentage: 95 },
        { subject: 'English Home Language', percentage: 90 }, // 8
        { subject: 'Mathematics', percentage: 80 },           // 7
        { subject: 'Physical Sciences', percentage: 70 },     // 6
        { subject: 'Life Sciences', percentage: 60 },         // 5
        { subject: 'Geography', percentage: 50 },             // 4
        { subject: 'Accounting', percentage: 35 },            // 0
    ];
    assert.equal(calculateMutAps(marks), 30);
});
