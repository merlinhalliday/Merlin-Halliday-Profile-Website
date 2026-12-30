pipeline {
    agent { label 'merlin-linux' }
    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
        buildDiscarder(logRotator(numToKeepStr: '25', artifactNumToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
        timestamps()
    }
    triggers { pollSCM('H/2 * * * *') }
    parameters {
        booleanParam(name: 'REHEARSE', defaultValue: false, description: 'Test and archive without activating')
        string(name: 'RESTORE', defaultValue: '', description: 'Promote a retained build number instead of rebuilding')
    }
    environment {
        PATH = "/var/lib/buildagent/testenv/bin:${env.PATH}"
        PYTHONDONTWRITEBYTECODE = '1'
    }
    stages {
        stage('Website') {
            steps {
                deleteDir()
                checkout scm
            }
        }
        stage('Pinned projects') {
            when { expression { !params.RESTORE } }
            steps { sh 'python ci/build.py checkout' }
        }
        stage('Assemble') {
            when { expression { !params.RESTORE } }
            steps {
                sh '''
                    python -m pip download --only-binary=:all: -q -r requirements.lock -d wheelhouse
                    python -m pip install --no-index --find-links=wheelhouse -q -r requirements.lock
                    python ci/build.py assemble --private /srv/profile-private
                    mv wheelhouse out/wheels
                '''
            }
        }
        stage('Verify AMO beta') {
            when { expression { !params.RESTORE } }
            steps { sh 'python ci/test_amo.py' }
        }
        stage('Test games and browser') {
            when { expression { !params.RESTORE } }
            steps { sh 'bash ci/test.sh' }
            post {
                always {
                    junit testResults: 'reports/*.xml', allowEmptyResults: false
                    script {
                        if (fileExists('reports/browser-failure.png')) {
                            archiveArtifacts artifacts: 'reports/browser-failure.png'
                        }
                    }
                }
            }
        }
        stage('Archive') {
            when { expression { !params.RESTORE } }
            steps {
                sh '''
                    python ci/build.py package
                    mkdir -m 700 "/srv/profile/packages/$BUILD_NUMBER"
                    cp release.tar.gz release.sha256 "/srv/profile/packages/$BUILD_NUMBER/"
                '''
                archiveArtifacts artifacts: 'out/site/release.json,out/checksums.sha256,release.sha256', fingerprint: true
            }
        }
        stage('Deploy and verify') {
            when { expression { !params.REHEARSE } }
            steps {
                sh 'bash release.sh "${RESTORE:-$BUILD_NUMBER}"'
                sh 'python ci/retain.py'
            }
        }
    }
}
