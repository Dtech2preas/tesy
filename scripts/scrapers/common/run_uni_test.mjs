#!/usr/bin/env node
/**
 * Reusable test runner for any university's module.js + data.json.
 *
 * Usage:
 *   node scripts/scrapers/common/run_uni_test.mjs uj
 *   node scripts/scrapers/common/run_uni_test.mjs --all
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '../../..');
const universitiesDir = path.join(rootDir, 'universities');
const globalHelper = JSON.parse(
    fs.readFileSync(path.join(rootDir, 'core', 'helper.json'), 'utf8')
);

const profiles = [
    {
        name: 'Distinction Student',
        aps: 42,
        fps: 540,
        marks: [
            { subject: 'English', percentage: 90 },
            { subject: 'English Home Language', percentage: 90 },
            { subject: 'English First Additional Language', percentage: 90 },
            { subject: 'Life Orientation', percentage: 90 },
            { subject: 'isiZulu', percentage: 90 },
            { subject: 'Mathematics', percentage: 90 },
            { subject: 'Physical Sciences', percentage: 90 },
            { subject: 'Life Sciences', percentage: 90 },
            { subject: 'Geography', percentage: 90 },
            { subject: 'Accounting', percentage: 90 },
            { subject: 'Technical Sciences', percentage: 90 },
            { subject: 'Technical Mathematics', percentage: 90 }
        ]
    },
    {
        name: 'Average Student',
        aps: 28,
        fps: 360,
        marks: [
            { subject: 'English', percentage: 60 },
            { subject: 'Mathematical Literacy', percentage: 60 },
            { subject: 'Life Sciences', percentage: 60 },
            { subject: 'Business Studies', percentage: 60 },
            { subject: 'History', percentage: 60 },
            { subject: 'Tourism', percentage: 60 }
        ]
    },
    {
        name: 'Low Student',
        aps: 20,
        fps: 240,
        marks: [
            { subject: 'English', percentage: 40 },
            { subject: 'Mathematical Literacy', percentage: 40 },
            { subject: 'History', percentage: 40 },
            { subject: 'Tourism', percentage: 40 },
            { subject: 'Life Orientation', percentage: 40 },
            { subject: 'Geography', percentage: 40 }
        ]
    }
];

async function testUniversity(uniId) {
    const uniDir = path.join(universitiesDir, uniId);
    const dataPath = path.join(uniDir, 'data.json');
    const modulePath = path.join(uniDir, 'module.js');
    const localHelperPath = path.join(uniDir, 'helper.json');

    const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
    const localHelper = fs.existsSync(localHelperPath)
        ? JSON.parse(fs.readFileSync(localHelperPath, 'utf8'))
        : {};

    const mod = await import(pathToFileURL(modulePath).href);
    const instance = new mod.default(uniId);
    instance.helperData = { ...globalHelper, ...localHelper };

    let totalCourses = 0;
    let runtimeErrors = 0;
    let distinctionEligible = 0;

    for (const faculty of Object.keys(data)) {
        const courses = data[faculty];
        if (!Array.isArray(courses)) continue;
        for (const course of courses) {
            totalCourses++;
            for (const profile of profiles) {
                try {
                    const res = instance.calculateEligibility(
                        course,
                        profile.marks,
                        profile.aps,
                        profile.fps
                    );
                    if (profile.name === 'Distinction Student' && res.likelihood > 0) {
                        distinctionEligible++;
                    }
                } catch (err) {
                    runtimeErrors++;
                    console.error(`[${uniId}] ERROR on "${course.course_name}" (${profile.name}): ${err.message}`);
                }
            }
        }
    }

    console.log(
        `${uniId.padEnd(14)} | courses: ${String(totalCourses).padStart(4)} | ` +
        `distinction eligible: ${String(distinctionEligible).padStart(4)}/${String(totalCourses).padEnd(4)} | ` +
        `runtime errors: ${runtimeErrors}`
    );
    return runtimeErrors;
}

const args = process.argv.slice(2);
const targets =
    args.length === 0 || args.includes('--all')
        ? fs
              .readdirSync(universitiesDir)
              .filter(d => fs.existsSync(path.join(universitiesDir, d, 'data.json')))
              .sort()
        : args;

let totalErrors = 0;
for (const uni of targets) {
    totalErrors += await testUniversity(uni);
}

process.exit(totalErrors > 0 ? 1 : 0);
