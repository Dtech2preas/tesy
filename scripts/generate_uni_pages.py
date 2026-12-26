import json
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT_DIR, "core", "university_meta.json"), "r", encoding="utf-8") as _f:
    UNIVERSITY_META = json.load(_f)

universities = [
    {"id": "stellenbosch", "name": "Stellenbosch University", "html": "stellenbosch.html"},
    {"id": "tut", "name": "Tshwane University of Technology (TUT)", "html": "tut.html"},

    {"id": "ul", "name": "University of Limpopo (UL)", "html": "ul.html"},
    {"id": "ump", "name": "University of Mpumalanga (UMP)", "html": "ump.html"},
    {"id": "univen", "name": "University of Venda (Univen)", "html": "univen.html"},
    {"id": "up", "name": "University of Pretoria (UP)", "html": "up.html"},
    {"id": "wits", "name": "University of the Witwatersrand (Wits)", "html": "wits.html"},
    {"id": "uj", "name": "University of Johannesburg (UJ)", "html": "uj.html"},
    {"id": "uwc", "name": "University of the Western Cape (UWC)", "html": "uwc.html"},
    {"id": "nwu", "name": "North-West University (NWU)", "html": "nwu.html"},
    {"id": "ukzn", "name": "University of KwaZulu-Natal (UKZN)", "html": "ukzn.html"},
    {"id": "ufh", "name": "University of Fort Hare (UFH)", "html": "ufh.html"},
    {"id": "cput", "name": "Cape Peninsula University of Technology (CPUT)", "html": "cput.html"},
    {"id": "ufs", "name": "University of the Free State (UFS)", "html": "ufs.html"},
    {"id": "vut", "name": "Vaal University of Technology (VUT)", "html": "vut.html"},
    {"id": "nmu", "name": "Nelson Mandela University (NMU)", "html": "nmu.html"},
    {"id": "dut", "name": "Durban University of Technology (DUT)", "html": "dut.html"},
    {"id": "cut", "name": "Central University of Technology (CUT)", "html": "cut.html"},
    {"id": "ru", "name": "Rhodes University (RU)", "html": "ru.html"},
    {"id": "spu", "name": "Sol Plaatje University (SPU)", "html": "spu.html"},
    {"id": "unizulu", "name": "University of Zululand (UNIZULU)", "html": "unizulu.html"},
    {"id": "smu", "name": "Sefako Makgatho Health Sciences University (SMU)", "html": "smu.html"},
    {"id": "mut", "name": "Mangosuthu University of Technology (MUT)", "html": "mut.html"},
    {"id": "wsu", "name": "Walter Sisulu University (WSU)", "html": "wsu.html"},
    {"id": "unisa", "name": "University of South Africa (UNISA)", "html": "unisa.html"},
]

template = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{uni_name} - Eligibility</title>
    <link rel="stylesheet" href="./core/styles.css">
    <script src="./core/theme.js"></script>
    <script src="./core/html2pdf.bundle.min.js"></script>
</head>
<body>

    <div class="hero-header fade-in">
        <button type="button" class="theme-toggle" onclick="toggleTheme()" aria-label="Toggle dark mode">&#127769; Dark</button>
        <h1 style="font-size: 1.3rem; margin-bottom: 8px;">{uni_name}</h1>
        <div class="header-actions">
            <a href="index.html" class="btn btn-outline" style="font-size: 0.82rem; padding: 6px 12px;">
                <svg class="icon" viewBox="0 0 24 24"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg>
                Back to Dashboard
            </a>
        </div>
    </div>

    <div class="card apply-banner slide-up">
        <div class="apply-banner-info">
            <strong>Official Applications</strong>
            <div class="closing-date">Closing date: {closing_date}</div>
        </div>
        <a href="{apply_url}" target="_blank" rel="noopener noreferrer" class="btn btn-primary" style="font-size: 0.82rem; padding: 7px 14px;">Apply Now &#8599;</a>
    </div>

    <div id="user-info" class="card hidden slide-up" style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px;">
        <!-- Injected via JS -->
    </div>

    <div class="card slide-up">
        <h2 class="card-title">
            <svg class="icon" viewBox="0 0 24 24"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
            Find a Course
        </h2>

        <div class="floating-group">
            <input type="text" id="search-input" class="floating-input" placeholder=" " oninput="filterDropdown()">
            <label class="floating-label">Search courses (e.g., Computer Science)</label>
        </div>

        <div style="text-align:center; color:#888; margin: 15px 0;">— OR —</div>

        <div class="floating-group">
            <select id="course-select" class="floating-input" onchange="selectCourseFromDropdown()">
                <option value="">-- Loading Courses... --</option>
            </select>
            <label class="floating-label">Select from List</label>
        </div>
    </div>

    <div id="selected-course-container" class="slide-up">
        <!-- Selected course card will appear here -->
    </div>

    <!-- Modal for Breakdown -->
    <div id="breakdown-modal" class="modal-overlay">
        <div class="modal-content">
            <button class="modal-close" onclick="closeBreakdownModal()">&times;</button>
            <h2 class="card-title" style="margin-top:0;">Eligibility Breakdown</h2>
            <div id="breakdown-content"></div>
        </div>
    </div>

    <script type="module">
        import {{ UniversityLoader }} from './core/engine.js';
        import {{ getLikelihoodClass }} from './core/engine_utils.js';
        import {{ generateDtechPDF }} from './core/pdf-engine.js';

        const uniId = '{uni_id}';
        let uniEngine = null;
        let allCourses = [];
        let userMarks = [];
        let userAps = 0;
        let userFps = 0;
        let currentSelectedCourse = null;

        async function init() {{
            const marksStr = localStorage.getItem('userMarks');
            if (!marksStr && uniId !== 'stellenbosch') {{
                document.getElementById('selected-course-container').innerHTML = `
                    <div class="card" style="text-align:center; border-color:var(--error-color);">
                        <h3 style="color:var(--error-color)">No subjects found</h3>
                        <p>Please go back to the dashboard and enter your subjects first.</p>
                        <a href="index.html" class="btn btn-primary" style="margin-top:15px;">Go to Dashboard</a>
                    </div>
                `;
                return;
            }}

            userMarks = JSON.parse(marksStr || '[]');
            userAps = parseInt(localStorage.getItem('userAps') || '0', 10);
            if ('{uni_id}' === 'univen') {{
                const {{ calculateUnivenAps }} = await import('./universities/univen/module.js');
                userAps = calculateUnivenAps(userMarks);
            }}
            userFps = parseInt(localStorage.getItem('userFps') || '0', 10);

            let subStrings = userMarks.filter(m => m.subject.toLowerCase() !== 'life orientation' && m.subject.toLowerCase() !== 'lo')
                                      .map(m => `${{m.subject}} (${{m.percentage}}%)`)
                                      .join(' &bull; ');

            let infoDiv = document.getElementById('user-info');
            if (userMarks.length) infoDiv.classList.remove('hidden');
            infoDiv.innerHTML = `
                <div>
                    <span style="display:block; color:#888; font-size:0.8em; text-transform:uppercase; letter-spacing:1px;">Your Profile</span>
                    <span style="font-size:1.5em; font-weight:bold; color:var(--primary-accent)">${{'{uni_id}' === 'univen' ? `UNIVEN APS: ${{userAps.toFixed(1)}}` : `APS: ${{userAps}}`}} <span style="color:#666; font-size:0.8em; font-weight:normal;">|</span> FPS: ${{userFps}}</span>
                </div>
                <div style="color: var(--muted-text); font-size: 0.85rem; flex: 1; text-align: right; min-width: 220px;">
                    ${{subStrings}}
                </div>
            `;

            try {{
                uniEngine = await UniversityLoader.load(uniId);
                allCourses = uniEngine.getCourses();
                populateDropdown(allCourses);
            }} catch(err) {{
                document.getElementById('selected-course-container').innerHTML = `
                    <div class="card" style="border-color:var(--error-color);">
                        <p style="color:var(--error-color)">Failed to load university data. Ensure you are running this through a local server.</p>
                    </div>
                `;
                console.error(err);
            }}
        }}

        function populateDropdown(coursesToDisplay) {{
            const select = document.getElementById('course-select');
            select.innerHTML = '<option value="">-- Select a Course --</option>';

            coursesToDisplay.forEach((course, index) => {{
                const mainIndex = allCourses.indexOf(course);
                let option = document.createElement('option');
                option.value = mainIndex;
                option.textContent = course.course_name;
                select.appendChild(option);
            }});
        }}

        window.filterDropdown = function() {{
            if (!uniEngine) return;
            let filter = document.getElementById('search-input').value;
            let filteredCourses = uniEngine.searchCourses(filter);
            populateDropdown(filteredCourses);

            document.getElementById('course-select').value = "";
            document.getElementById('selected-course-container').innerHTML = '';
            currentSelectedCourse = null;
        }}

        window.selectCourseFromDropdown = function() {{
            const select = document.getElementById('course-select');
            const selectedIndex = select.value;

            if (selectedIndex === "") {{
                document.getElementById('selected-course-container').innerHTML = '';
                currentSelectedCourse = null;
                return;
            }}

            currentSelectedCourse = allCourses[selectedIndex];
            renderCourseCard(currentSelectedCourse);
        }}

        function renderCourseCard(course) {{
            const container = document.getElementById('selected-course-container');

            const describeGroup = group => (Array.isArray(group) ? group : [group]).filter(s => s.subject).map(s => {{
                if (uniId === 'stellenbosch' && course.source_url) {{
                    const range = s.below_percentage === undefined ? '' : ` to below ${{s.below_percentage}}%`;
                    return `${{s.subject}} ${{s.percentage}}%${{range}}`;
                }}
                const level = s.level && s.level !== 'Unspecified' ? ` (Level ${{s.level}})` : '';
                const percentage = s.percentage ? ` (${{String(s.percentage).replace(/%$/, '')}}%)` : '';
                return `${{s.subject}}${{level}}${{percentage}}`;
            }}).join(' OR ');

            let reqsHtml = '';
            if (course.required_subjects && course.required_subjects.length > 0) {{
                let subs = course.required_subjects.map(group => {{
                    const reqStr = describeGroup(group);
                    if (!reqStr) return '';
                    return `<div style="background:rgba(255,255,255,0.05); padding:8px 12px; border-radius:4px; margin-bottom:5px;">${{reqStr}}</div>`;
                }}).filter(str => str !== '').join('');
                reqsHtml = subs ? `<div style="margin: 10px 0;">${{subs}}</div>` : '<p style="color:var(--muted-text);">None specified.</p>';
            }} else if (!course.requirement_routes && !course.min_subjects) {{
                reqsHtml = `<p style="color:var(--muted-text);">None specified.</p>`;
            }}
            if (course.requirement_routes) {{
                const routes = course.requirement_routes.map(route => `<li><strong>${{route.label}}</strong><ul>${{route.subjects.map(group => `<li>${{describeGroup(group)}}</li>`).join('')}}</ul></li>`).join('');
                reqsHtml += `<p>Meet all requirements in one of the following routes:</p><ul>${{routes}}</ul>`;
            }}
            if (course.min_subjects) {{
                const {{ count, percentage, subjects }} = course.min_subjects;
                reqsHtml += `<p>${{count}} subjects at ${{percentage}}% each${{subjects ? ` from: ${{subjects.join(', ')}}` : ', excluding Life Orientation'}}.</p>`;
            }}

            const subjectChoices = course.subject_choices || [];
            for (const {{ count, subjects, level, percentage }} of Array.isArray(subjectChoices) ? subjectChoices : [subjectChoices]) {{
                const minimum = '{uni_id}' === 'univen' ? `${{percentage}}%` : `Level ${{level}}`;
                reqsHtml += `<div style="margin:10px 0;">${{count}} ${{subjects ? `of: ${{subjects.join(', ')}}` : ('{uni_id}' === 'univen' ? 'recognised subjects' : 'additional content subjects')}} (${{minimum}} each)</div>`;
            }}

            let scoreHtml = [];
            for (const [subject, aps] of Object.entries(course.aps_by_subject || {{}})) {{
                scoreHtml.push(`<div class="stat-box" style="padding:8px;"><span class="stat-label">APS with ${{subject}}</span><strong>${{aps}}</strong></div>`);
            }}
            if (course.aps && ('{uni_id}' !== 'univen' || !course.aps_range)) scoreHtml.push(`<div class="stat-box" style="padding:8px;"><span class="stat-label">${{'{uni_id}' === 'univen' ? 'Minimum UNIVEN APS' : 'APS'}}</span><span style="font-size:1.25rem; font-weight:bold; color:var(--text-color);">${{course.aps}}</span></div>`);
            if (course.aps_range) scoreHtml.push(`<div class="stat-box" style="padding:8px;"><span class="stat-label">APS Range</span><span style="font-size:1.25rem; font-weight:bold; color:var(--text-color);">${{course.aps_range}}</span></div>`);
            if (course.fps) scoreHtml.push(`<div class="stat-box" style="padding:8px;"><span class="stat-label">FPS</span><span style="font-size:1.25rem; font-weight:bold; color:var(--text-color);">${{course.fps}}</span></div>`);
            if (course.nsc_average !== undefined) {{
                const range = course.nsc_average_below === undefined ? '' : ` to below ${{course.nsc_average_below}}%`;
                scoreHtml.push(`<div class="stat-box" style="padding:8px;"><span class="stat-label">NSC average (excluding Life Orientation)</span><strong>${{course.nsc_average}}%${{range}}</strong></div>`);
            }}

            let detailsHtml = scoreHtml.length > 0 || uniId === 'stellenbosch' ? scoreHtml.join('') : '<div class="stat-box" style="padding:8px;"><span class="stat-label">APS</span><span style="font-size:1.25rem; font-weight:bold; color:var(--text-color);">N/A</span></div>';

            let nonAcademicHtml = '';
            if (course.nonAcademicRequirements && course.nonAcademicRequirements.length > 0) {{
                let naList = course.nonAcademicRequirements.map(req => `<li>${{req}}</li>`).join('');
                nonAcademicHtml = `
                    <div style="margin-top: 20px; padding: 15px; background: rgba(255,255,255,0.05); border-left: 4px solid #ffaa00; border-radius: 4px;">
                        <h4 style="color:#ffaa00; margin-top:0; margin-bottom:10px; text-transform:uppercase; font-size:0.9em; letter-spacing:1px;">Additional Admission Requirements</h4>
                        <ul style="color:var(--muted-text); margin-bottom:0; padding-left:18px; font-size:0.88rem;">
                            ${{naList}}
                        </ul>
                    </div>
                `;
            }}


            let extraInfo = '';
            if (course.duration) extraInfo += ` • ${{course.duration}} years`;
            if (course.course_code) extraInfo += ` • Code: ${{course.course_code}}`;
            if ('{uni_id}' === 'ump') {{
                if (course.source_page) extraInfo += ` • <a href="https://www.ump.ac.za/getattachment/Study-with-us/Application-Process/Online-Applications/Undergraduate-Programmes.pdf.aspx?lang=en-US#page=${{course.source_page}}">Official UMP prospectus, p. ${{course.source_page}}</a>`;
                if (course.source_url) extraInfo += ` • <a href="${{course.source_url}}">Official UMP programme page</a>`;
            }}
            if ('{uni_id}' === 'univen' && course.source_url) extraInfo += ` • <a href="${{course.source_url}}">Official 2027 prospectus, PDF p. ${{course.source_page}}</a>`;
            if (uniId === 'stellenbosch' && course.source_url) {{
                const sourceLabel = course.source_url.includes('yearbook') ? 'Official 2027 yearbook' : 'Official 2027 prospectus';
                extraInfo += ` • <a href="${{course.source_url}}">${{sourceLabel}}</a>`;
                if (course.supplementary_source_url) extraInfo += ` • <a href="${{course.supplementary_source_url}}">Faculty admission guidance</a>`;
            }}

            const notesHtml = course.admission_notes?.length
                ? `<h4>Admission notes</h4><ul>${{course.admission_notes.map(note => `<li>${{note}}</li>`).join('')}}</ul>` : '';
            const ncvHtml = course.ncv_requirements ? `<h4>Separate NCV route</h4><p>${{course.ncv_requirements}}</p>` : '';

            container.innerHTML = `
                <div class="card fade-in" style="border-top: 4px solid var(--primary-accent);">
                    <div style="color:var(--primary-accent); font-size:0.9em; text-transform:uppercase; letter-spacing:1px; margin-bottom:5px;">
                        ${{course.facultyName || 'Course Detail'}} ${{extraInfo}}
                    </div>
                    <h2 style="margin-top:0; font-size:1.2rem; color:var(--text-color);">${{course.course_name}}</h2>

                    <div style="display:flex; flex-wrap:wrap; gap:15px; margin: 20px 0;">
                        ${{detailsHtml}}
                    </div>

                    <h4 style="color:#888; margin-bottom:10px; text-transform:uppercase; font-size:0.9em; letter-spacing:1px;">Required Subjects</h4>
                    ${{reqsHtml}}
                    ${{notesHtml}}
                    ${{ncvHtml}}
                    ${{'{uni_id}' === 'univen' ? `${{nonAcademicHtml}}<p>UNIVEN also checks the NSC endorsement and general admission requirements in the prospectus.</p>` : ''}}
                    ${{uniId === 'stellenbosch' ? `${{nonAcademicHtml}}<p>Stellenbosch also checks the relevant NSC endorsement and applies faculty selection criteria.</p>` : ''}}

                    <div id="check-instruction" style="margin-top: 20px; padding: 15px; background: rgba(255,255,255,0.05); border: 1px solid var(--primary-accent); border-radius: 4px; text-align: center;">
                        ${{course.manual_review ? `<h4>Confirm with the university</h4><p>${{course.manual_review}}</p>` : !userMarks.length && uniId === 'stellenbosch' ? `<a href="index.html">Enter your marks to check the published minimums</a>` : `
                        <h4 style="color:var(--primary-accent); margin-top:0; margin-bottom:10px; text-transform:uppercase; font-size:1em; letter-spacing:1px;">Calculate My Eligibility</h4>
                        <button id="calculate-btn" class="btn btn-primary" style="margin-top:15px; margin-left:auto; margin-right:auto;" onclick="window.runEligibilityCheck()">Calculate Results</button>
                        `}}
                    </div>

                    <div id="check-loader" class="hidden">
                        <div class="loader"></div>
                        <div class="loader-text">Analyzing your profile...</div>
                    </div>

                    <div id="eligibility-result" class="hidden fade-in" style="margin-top: 25px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.1); text-align:center;">
                        <!-- Results injected here -->
                    </div>
                </div>
            `;
        }}

        window.runEligibilityCheck = function() {{
            if (!currentSelectedCourse || !uniEngine) return;
            const course = currentSelectedCourse;

            const instruction = document.getElementById('check-instruction');
            const loader = document.getElementById('check-loader');
            const resultBox = document.getElementById('eligibility-result');

            if (resultBox && !resultBox.classList.contains('hidden')) return; // Already showing result

            if (instruction) instruction.style.display = 'none';
            if (resultBox) resultBox.classList.add('hidden');
            if (loader) loader.classList.remove('hidden');

            setTimeout(() => {{
                if (course !== currentSelectedCourse || !resultBox.isConnected) return;
                let result = uniEngine.calculateEligibility(currentSelectedCourse, userMarks, userAps, userFps);
                window.currentBreakdownData = result.breakdown;

                loader.classList.add('hidden');

                let likelihoodClass = getLikelihoodClass(result.likelihood);
                let colorClass = '';
                if(likelihoodClass === 'likelihood-100') colorClass = 'var(--success-color)';
                else if(likelihoodClass === 'likelihood-high') colorClass = '#a2ff00';
                else if(likelihoodClass === 'likelihood-med') colorClass = '#ffaa00';
                else colorClass = 'var(--error-color)';

                const heading = uniId === 'stellenbosch' && currentSelectedCourse.source_url
                    ? `<div style="font-weight:bold; color:${{result.status === 'eligible' ? 'var(--success-color)' : 'var(--error-color)'}}; margin:15px 0;">${{result.status === 'eligible' ? 'Meets published marks' : 'Published marks not met'}}</div>`
                    : `<div style="text-transform: uppercase; letter-spacing: 1px; color: #888; font-size:0.9em;">Likelihood of Acceptance</div>
                       <div style="font-size: 4em; font-weight: bold; color: ${{colorClass}}; line-height:1; margin: 15px 0;">${{result.likelihood}}%</div>`;
                resultBox.innerHTML = `
                    ${{heading}}
                    <div style="font-size: 0.95rem; color: var(--muted-text); margin-bottom: 16px;">${{result.reason}}</div>
                    <button class="btn btn-outline" onclick="openBreakdownModal()">
                        <svg class="icon" viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z"/></svg>
                        View Detailed Breakdown
                    </button>
                    <button class="btn btn-outline" style="margin-left:10px; border-color:transparent;" onclick="document.getElementById('check-instruction').style.display='block'; document.getElementById('eligibility-result').classList.add('hidden');">Re-calculate</button>
                    <button class="btn btn-primary btn-block" style="margin-top: 15px;" onclick="downloadPDF('eligibility-result', 'DTECH_${{currentSelectedCourse.course_name.replace(/\\s+/g, '_')}}_Eligibility.pdf', '${{currentSelectedCourse.course_name}} Eligibility Report')">
                        <svg class="icon" viewBox="0 0 24 24"><path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/></svg>
                        Download Result as PDF
                    </button>
                `;
                resultBox.classList.remove('hidden');
            }}, 800);
        }}

        window.openBreakdownModal = function() {{
            let breakdown = window.currentBreakdownData;
            if (!breakdown) return;
            const modal = document.getElementById('breakdown-modal');
            const content = document.getElementById('breakdown-content');

            let tableHtml = `
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Requirement</th>
                            <th>Required Mark</th>
                            <th>Your Subject</th>
                            <th>Your Mark</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
            `;

            breakdown.forEach(item => {{
                let statusColor = item.status === 'Pass' ? 'var(--success-color)' : 'var(--error-color)';
                tableHtml += `
                    <tr>
                        <td>${{item.requirement}}</td>
                        <td>${{item.requiredMark}}</td>
                        <td>${{item.userSubject}}</td>
                        <td>${{item.userMark}}</td>
                        <td style="color:${{statusColor}}; font-weight:bold;">${{item.status}}</td>
                    </tr>
                `;
            }});

            tableHtml += `
                    </tbody>
                </table>
            `;

            content.innerHTML = tableHtml;
            modal.style.display = 'flex';
        }}

        window.closeBreakdownModal = function() {{
            document.getElementById('breakdown-modal').style.display = 'none';
        }}

        window.onclick = function(event) {{
            const modal = document.getElementById('breakdown-modal');
            if (event.target === modal) {{
                modal.style.display = 'none';
            }}
        }}

        window.downloadPDF = function(containerId, filename, title) {{
            const element = document.getElementById(containerId);

            // To ensure we get the course details too, we grab the parent container
            // since 'eligibility-result' only has the percentage. We want the full card.
            const fullCard = document.getElementById('selected-course-container');

            generateDtechPDF({{
                element: fullCard,
                filename: filename,
                title: title
            }});
        }};

        window.onload = init;
    </script>
</body>
</html>
"""

for uni in universities:
    meta = UNIVERSITY_META.get(uni['id'], {})
    out_path = os.path.join(ROOT_DIR, uni['html'])
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(template.format(
            uni_name=uni['name'],
            uni_id=uni['id'],
            apply_url=meta.get('apply_url', '#'),
            closing_date=meta.get('closing_date', 'Check official university portal'),
        ))
    print(f"Generated {uni['html']}")
