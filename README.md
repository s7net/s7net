<a href="https://s7net.ir">
<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/hero-dark-phone.svg">
  <source media="(max-width: 600px)" srcset="art/hero-light-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="art/hero-dark.svg">
  <img src="art/hero-light.svg" width="100%" alt="~/AmirHossein, DevOps engineer. I run Linux servers and build tools for them. Drawing of nine servers behind a load balancer: one falls over, its traffic moves to the other eight, an alert goes out on Telegram, and it restarts by itself.">
</picture>
</a>

When I catch myself doing a job twice, I write a script for it, usually in plain Bash, because it runs on any server without installing anything first. I also make apps that teach people something.

**[s7net.ir](https://s7net.ir)** has the full story, and you can knock the servers over yourself there. To reach me, write on **[Telegram](https://t.me/s7net)**.

## Work

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/s7net/ControlH"><img src="art/controlh.webp" width="100%" alt="ControlH listing the servers of a Hetzner project, with sample data"></a>
      <h3><a href="https://github.com/s7net/ControlH">ControlH</a></h3>
      <p>A web panel for Hetzner Cloud: every project, server and IP in one place. One command installs it, and it needs no database. My fork of <a href="https://github.com/ErfJabs/Hector">ErfJabs/Hector</a>.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/s7net/MonitorFlare"><img src="art/monitorflare.webp" width="100%" alt="MonitorFlare status page in Persian showing 24 hours of uptime"></a>
      <h3><a href="https://github.com/s7net/MonitorFlare">MonitorFlare</a></h3>
      <p>Uptime monitoring and a status page on your own Cloudflare account, with no server to maintain. My fork of <a href="https://github.com/ByteHolic/MonitorFlare">ByteHolic/MonitorFlare</a>, plus a <a href="https://github.com/s7net/monitorflare-node">Rust agent</a> for server metrics.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/s7net/LinuxCMD"><img src="art/linuxcmd.webp" width="100%" alt="LinuxCMD home page in Persian with a penguin and an in-browser terminal"></a>
      <h3><a href="https://github.com/s7net/LinuxCMD">LinuxCMD</a></h3>
      <p>A Persian reference for Linux: more than 1,690 commands taken apart flag by flag, with a simulated terminal. <a href="https://linux-cmd-one.vercel.app">Open it</a>.</p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/s7net/Ghabooli"><img src="art/ghabooli.webp" width="100%" alt="Three phone screens from the Ghabooli driving theory game"></a>
      <h3><a href="https://github.com/s7net/Ghabooli">Ghabooli</a></h3>
      <p>The Iranian driving theory test as a game, with 283 road signs and full mock exams. Works offline. <a href="https://ghabooli.pages.dev">Play it</a>.</p>
    </td>
  </tr>
</table>

## Command-line tools

- **[gsh](https://github.com/s7net/GlyNet-Shell)** manages SSH to all your servers from one jump host
- **[archiver](https://github.com/s7net/archiver)** backs up databases and files, encrypts them and sends them to Telegram or Discord
- **[certy](https://github.com/s7net/certy)** gets a free SSL certificate with one command, even without root
- **[zone cloner](https://github.com/s7net/cloudflare-zone-cloner)** copies a Cloudflare zone's rules and settings to another domain or account

## Stack

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/stack-dark-phone.svg">
  <source media="(max-width: 600px)" srcset="art/stack-light-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="art/stack-dark.svg">
  <img src="art/stack-light.svg" width="100%" alt="A server rack with one unit per topic. Systems: Debian, Ubuntu, AlmaLinux, CentOS, Alpine. Hosting: Hetzner, Azure, DigitalOcean, Infomaniak, Cloudflare, Asiatech. Infrastructure: Docker, Kubernetes, Terraform, Ansible, Nginx. Delivery: GitHub Actions, GitLab CI. Monitoring: Prometheus, Grafana, Netdata, ELK Stack, Datadog, New Relic. Networking: routing, firewalls, tunnels, Xray Core, CDN. Data: MySQL, PostgreSQL, MongoDB, Redis, SQLite, S3, Rclone. Languages: Bash, Python, PHP, Go, TypeScript, C++.">
</picture>
