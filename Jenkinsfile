// Runs the Android tests. Setup is described under "Jenkins" in README.md.
pipeline {
  agent { label 'android' }

  parameters {
    string(name: 'APK', defaultValue: '', description: 'Path on the Jenkins machine, or https address, of the Android build')
    string(name: 'AVD', defaultValue: 'dailymotion-tests', description: 'Emulator to start')
    string(name: 'TESTS', defaultValue: '', description: 'Optional: only tests whose name contains this, such as login')
  }

  options {
    disableConcurrentBuilds()   // one emulator and one test account
    timeout(time: 45, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '30'))
  }

  stages {
    stage('Android tests') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dailymotion-test',
                                          usernameVariable: 'DM_TEST_EMAIL',
                                          passwordVariable: 'DM_TEST_PASSWORD')]) {
          // Single quotes: the shell reads the values, so Jenkins never puts them in the script.
          sh '''
            if [ -n "$TESTS" ]; then ci/run_android.sh -k "$TESTS"; else ci/run_android.sh; fi
          '''
        }
      }
    }
  }

  post {
    always {
      junit testResults: 'results.xml', allowEmptyResults: true
      archiveArtifacts artifacts: 'allure-report/*/index.html', excludes: 'allure-report/latest/**', allowEmptyArchive: true
    }
  }
}
