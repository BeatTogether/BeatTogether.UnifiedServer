using BeatTogether.Status.Api.Controllers.Services;
using Microsoft.Extensions.Hosting;

namespace BeatTogether.UnifiedServer;

// The dedicated instance service shares this host. There is no remote node list to poll.
internal sealed class LocalServerAvailability : IServerAvailability
{
    private readonly IHostApplicationLifetime _host;

    public LocalServerAvailability(IHostApplicationLifetime host) => _host = host;

    public bool IsOnline => _host.ApplicationStarted.IsCancellationRequested
                            && !_host.ApplicationStopping.IsCancellationRequested;
}
