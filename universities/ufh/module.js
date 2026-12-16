import { UniversityModule } from '../../core/engine.js';
import { calculateStandardLikelihood } from '../../core/shared_calculator.js';

class UFHModule extends UniversityModule {
    constructor(uniId = 'ufh') {
        super(uniId);
    }

    calculateEligibility(course, userMarks, userAps, userFps) {
        return calculateStandardLikelihood(course, userMarks, userAps, userFps, this.helperData);
    }
}

export default UFHModule;
