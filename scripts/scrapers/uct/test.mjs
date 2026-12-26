import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import Uct from '../../../universities/uct/module.js';

const readJson = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const courses = Object.values(readJson('../../../universities/uct/data.json')).flat();
const uct = new Uct('uct');
uct.helperData = readJson('../../../core/helper.json');

test('UCT calculates FPS from top 6 non-LO subjects', () => {
    const sample = courses.find(c => c.bands && c.bands.length > 0);
    assert.ok(sample, 'Should find a banded UCT course');
    const marks = [
        { subject: 'Life Orientation', percentage: 100 },
        { subject: 'English Home Language', percentage: 85 },
        { subject: 'Mathematics', percentage: 90 },
        { subject: 'Physical Sciences', percentage: 88 },
        { subject: 'Life Sciences', percentage: 82 },
        { subject: 'Accounting', percentage: 80 },
        { subject: 'Geography', percentage: 75 },
    ];
    // Top 6 non-LO: 90+88+85+82+80+75 = 500
    const res = uct.calculateEligibility({ ...sample, selectedBand: sample.bands[0] }, marks, 40, 0);
    const fpsRow = res.breakdown.find(r => r.requirement === 'FPS');
    assert.ok(fpsRow, 'FPS breakdown row should exist');
    assert.equal(fpsRow.userMark, 500);
});
