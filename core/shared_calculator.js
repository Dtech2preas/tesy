import { checkSubjectMatch, isGarbage, isAdditionalSubject, getAdditionalSubjectCount, levelToMinPercent, getMinForRequirement } from './engine_utils.js';

export function calculateStandardLikelihood(course, userMarks, userAps, userFps, helperData) {
    if (course.manual_review) {
        return { likelihood: 0, status: "manual-review", reason: course.manual_review, breakdown: [] };
    }
    let hardFailReason = null;
    let usedSubjects = new Set();
    let additionalRequirements = [];
    let breakdown = [];

    if (course.required_subjects && Array.isArray(course.required_subjects)) {
        let groupedReqs = [];
        let currentGroup = [];
        for (let i = 0; i < course.required_subjects.length; i++) {
            let req = course.required_subjects[i];

            if (Array.isArray(req)) {
                let validReqs = req.filter(r => {
                    let s = typeof r === 'object' ? r.subject : r;
                    return s && !isGarbage(s);
                }).map(r => typeof r === 'string' ? { subject: r } : r);

                if (validReqs.length > 0) {
                    if (currentGroup.length > 0) groupedReqs.push(currentGroup);
                    groupedReqs.push(validReqs);
                    currentGroup = [];
                }
                continue;
            }

            if (typeof req === 'string') req = { subject: req };
            if (!req || !req.subject || isGarbage(req.subject)) continue;

            if (isAdditionalSubject(req.subject)) {
                additionalRequirements.push(req);
                continue;
            }

            let sLower = req.subject.toLowerCase().trim();
            if (sLower.startsWith('or ') || sLower.includes(' or ') || sLower.includes(' / ')) {
                // We need to split the string into actual separate items so checkSubjectMatch can evaluate them individually
                let parts = req.subject.split(/\s+or\s+|\s+OR\s+|\s+\/\s+/);

                // If it started with "or ", the first part might be empty
                let validParts = parts.filter(p => p.trim() && !isGarbage(p));

                if (validParts.length > 0) {
                    let newReqs = validParts.map(p => { return { ...req, subject: p.trim() }; });

                    if (currentGroup.length === 0 && groupedReqs.length > 0) {
                        groupedReqs[groupedReqs.length - 1].push(...newReqs);
                    } else {
                        currentGroup.push(...newReqs);
                    }
                }
            } else {
                if (currentGroup.length > 0) {
                    groupedReqs.push(currentGroup);
                }
                currentGroup = [req];
            }
        }
        if (currentGroup.length > 0) {
            groupedReqs.push(currentGroup);
        }

        let mergedGroups = [];
        for (let grp of groupedReqs) {
            if (mergedGroups.length > 0) {
                let lastGrp = mergedGroups[mergedGroups.length - 1];
                let isMath1 = grp[0].subject.toLowerCase().includes('math');
                let isMath2 = lastGrp[0].subject.toLowerCase().includes('math');
                let isEng1 = grp[0].subject.toLowerCase().includes('english');
                let isEng2 = lastGrp[0].subject.toLowerCase().includes('english');

                if ((isMath1 && isMath2) || (isEng1 && isEng2)) {
                    lastGrp.push(...grp);
                } else {
                    mergedGroups.push(grp);
                }
            } else {
                mergedGroups.push(grp);
            }
        }

        for (let group of mergedGroups) {
            let passedOr = false;
            let bestMatchedSubject = null;
            let bestMatchedMark = null;

            for (let subj of group) {
                const subjectName = typeof subj === 'object' ? subj.subject || subj : subj;

                const minPct = getMinForRequirement(subj);

                for (let mark of userMarks) {
                    if (usedSubjects.has(mark.subject)) continue;

                    const matchedMark = checkSubjectMatch(subjectName, [mark], helperData);
                    if (matchedMark !== null) {
                        if (minPct === 0 || matchedMark.percentage >= minPct - 15) {
                            if (!bestMatchedMark || matchedMark.percentage > bestMatchedMark.percentage) {
                                bestMatchedMark = matchedMark;
                            }
                        }
                    }
                }
            }

            if (bestMatchedMark) {
                passedOr = true;
                usedSubjects.add(bestMatchedMark.subject);
                const passedMin = group.some(s => {
                    const m = getMinForRequirement(s);
                    return m === 0 || bestMatchedMark.percentage >= m;
                });
                breakdown.push({
                    requirement: group.map(s => typeof s === 'object' ? (s.subject || s) : s).join(' OR '),
                    requiredMark: group.map(s => getMinForRequirement(s) + '%').join(' OR '),
                    userSubject: bestMatchedMark.subject,
                    userMark: bestMatchedMark.percentage + '%',
                    status: passedMin ? "Pass" : "Borderline"
                });
            }

            if (!passedOr) {
                const subjNames = group.map(s => typeof s === 'object' ? (s.subject || s) : s).join(' OR ');
                const minPcts = group.map(s => getMinForRequirement(s) + '%').join(' OR ');
                breakdown.push({
                    requirement: subjNames,
                    requiredMark: minPcts,
                    userSubject: "None/Too Low",
                    userMark: "-",
                    status: "Fail"
                });
                hardFailReason = `Missing or significantly below required subject(s): ${subjNames}`;
                return { likelihood: 0, status: "ineligible", reason: hardFailReason, breakdown: breakdown };
            }
        }
        course._mergedGroups = mergedGroups;

        course._additionalRequirementsCalculated = [];
        for (let req of additionalRequirements) {
            let neededCount = getAdditionalSubjectCount(req.subject);
            let minPct = getMinForRequirement(req);

            for (let j = 0; j < neededCount; j++) {
                let bestUnusedMark = null;
                for (let mark of userMarks) {
                    if (usedSubjects.has(mark.subject) || mark.subject.toLowerCase() === 'life orientation' || mark.subject.toLowerCase() === 'lo') continue;

                    if (minPct === 0 || mark.percentage >= minPct - 15) {
                        if (!bestUnusedMark || mark.percentage > bestUnusedMark.percentage) {
                            bestUnusedMark = mark;
                        }
                    }
                }

                if (bestUnusedMark) {
                    usedSubjects.add(bestUnusedMark.subject);
                    course._additionalRequirementsCalculated.push({ req: req, mark: bestUnusedMark });
                    breakdown.push({
                        requirement: typeof req === 'object' ? (req.subject || req) : req,
                        requiredMark: minPct + '%',
                        userSubject: bestUnusedMark.subject,
                        userMark: bestUnusedMark.percentage + '%',
                        status: "Pass"
                    });
                } else {
                    breakdown.push({
                        requirement: typeof req === 'object' ? (req.subject || req) : req,
                        requiredMark: minPct + '%',
                        userSubject: "None/Too Low",
                        userMark: "-",
                        status: "Fail"
                    });
                    hardFailReason = `Not enough additional subjects meeting the requirements for: ${req.subject}`;
                    return { likelihood: 0, status: "ineligible", reason: hardFailReason, breakdown: breakdown };
                }
            }
        }
    }

    let minScore = null;
    let userScore = null;
    let maxSpread = 12.0;
    let scoreName = "";

    if (course.aps !== undefined || course.aps_range !== undefined) {
        minScore = course.aps !== undefined ? parseInt(course.aps, 10) : parseInt(String(course.aps_range).split('-')[0], 10);
        if (isNaN(minScore) || minScore === 0) minScore = null;
    }

    if (minScore !== null) {
        if (minScore >= 55) {
            const nonLo = userMarks.filter(m => {
                const s = m.subject.toLowerCase();
                return s !== 'life orientation' && s !== 'lo';
            });
            userScore = nonLo.length > 0
                ? Math.round(nonLo.reduce((sum, m) => sum + m.percentage, 0) / nonLo.length)
                : 0;
            maxSpread = 25.0;
            scoreName = "NSC Average";
        } else {
            userScore = Math.min(userAps, 56);
            maxSpread = 10.0;
            scoreName = "APS";
        }
        breakdown.push({
            requirement: scoreName,
            requiredMark: minScore,
            userSubject: scoreName === "NSC Average" ? "Your NSC Average" : "Total APS",
            userMark: scoreName === "NSC Average" ? `${userScore}%` : userScore,
            status: userScore >= minScore ? "Pass" : "Fail"
        });
    } else if (course.fps !== undefined) {
        minScore = parseInt(course.fps, 10);
        if (!isNaN(minScore) && minScore > 0) {
            userScore = userFps;
            maxSpread = 120.0;
            scoreName = "FPS";
            breakdown.push({
                requirement: "FPS",
                requiredMark: minScore,
                userSubject: "Total FPS",
                userMark: userScore,
                status: userScore >= minScore ? "Pass" : "Fail"
            });
        } else {
            minScore = null;
        }
    }

    let likelihood;
    let status = "eligible";
    let reason = `Strong match – ${scoreName} strength and subject performance`;

    if (minScore === null) {
        likelihood = 70;
        reason = "Meets all published requirements";
    } else {
        const relative = (userScore - minScore) / maxSpread;
        let strength = Math.max(0, Math.min(100, 55 + relative * 45));

        let avgSubjectScore = 100;
        let subjectScores = [];

        const scoreSubject = (pct, minPct) => {
            if (minPct <= 0) return 100;
            if (pct >= minPct) {
                return Math.max(55, Math.min(100, 55 + ((pct - minPct) / Math.max(1, 100 - minPct)) * 45));
            }
            return Math.max(10, 55 - (minPct - pct) * 3);
        };

        if (course._mergedGroups && course._mergedGroups.length > 0) {
            for (let group of course._mergedGroups) {
                let bestScore = 0;
                let hasMinRequirement = false;

                for (let subj of group) {
                    const subjectName = typeof subj === 'object' ? subj.subject || subj : subj;
                    const matchedUserMark = checkSubjectMatch(subjectName, userMarks, helperData);

                    const minPct = getMinForRequirement(subj);
                    if (minPct > 0) hasMinRequirement = true;

                    if (matchedUserMark !== null && minPct > 0) {
                        bestScore = Math.max(bestScore, scoreSubject(matchedUserMark.percentage, minPct));
                    } else if (matchedUserMark !== null && minPct === 0) {
                        bestScore = 100;
                    }
                }
                subjectScores.push(hasMinRequirement ? bestScore : 100);
            }
        }

        if (course._additionalRequirementsCalculated && course._additionalRequirementsCalculated.length > 0) {
            for (let addReq of course._additionalRequirementsCalculated) {
                const minPct = getMinForRequirement(addReq.req);
                subjectScores.push(scoreSubject(addReq.mark.percentage, minPct));
            }
        }

        if (subjectScores.length > 0) {
            avgSubjectScore = subjectScores.reduce((a, b) => a + b, 0) / subjectScores.length;
        }

        likelihood = Math.round(0.55 * avgSubjectScore + 0.45 * strength);
        likelihood = Math.max(10, Math.min(100, likelihood));

        if (userScore < minScore) {
            const diff = minScore - userScore;
            const maxGrace = scoreName === "FPS" ? 60 : scoreName === "NSC Average" ? 10 : 4;
            if (diff > maxGrace) {
                return {
                    likelihood: 0,
                    status: "ineligible",
                    reason: `Below minimum ${scoreName} (needed ${minScore}, have ${userScore})`,
                    breakdown: breakdown
                };
            }
            likelihood = Math.max(10, Math.min(35, likelihood));
            reason = `Slightly below minimum ${scoreName} (by ${diff} points) – borderline chance`;
        } else {
            if (likelihood < 50) {
                reason = "Meets minimum but borderline – low but possible chance";
            } else if (likelihood < 65) {
                reason = "Meets minimum – decent chance";
            } else if (likelihood < 80) {
                reason = "Good match – solid chance";
            } else {
                reason = "Strong match – very competitive chance";
            }
        }
    }

    return { likelihood: Math.round(likelihood), status, reason, breakdown: breakdown };
}
