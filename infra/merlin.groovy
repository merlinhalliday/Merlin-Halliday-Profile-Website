import hudson.slaves.*
import hudson.model.*
import jenkins.model.Jenkins
def j=Jenkins.get()
if (!j.getNode("vps")) {
  def agent = new DumbSlave("vps", "/var/lib/buildagent/work", new JNLPLauncher())
  agent.setNumExecutors(1)
  agent.setLabelString("merlin-linux")
  agent.setMode(Node.Mode.EXCLUSIVE)
  j.addNode(agent)
}
j.setNumExecutors(0)
// The local agent connects over WebSocket via the loopback HTTP listener.
j.setSlaveAgentPort(-1)
j.save()
def f = new File(j.rootDir, 'secrets/merlin-agent')
f.text = j.getComputer('vps').getJnlpMac()
