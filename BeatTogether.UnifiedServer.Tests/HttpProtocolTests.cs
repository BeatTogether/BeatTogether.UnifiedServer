using BeatTogether.Core.Abstractions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Microsoft.Extensions.Hosting;
using Moq;
using Newtonsoft.Json.Linq;
using Xunit;

namespace BeatTogether.UnifiedServer.Tests;

public sealed class HttpProtocolTests
{
    private static async Task<IHost> StartHost()
    {
        var host = Program.CreateUnifiedServer(Array.Empty<string>())
            .ConfigureAppConfiguration(c => c.AddInMemoryCollection(new Dictionary<string, string?> {
                ["Status:MinimumAppVersion"] = "1.47.0"
            }))
            .ConfigureServices(s => s.Replace(ServiceDescriptor.Singleton(Mock.Of<ILayer2>())))
            .ConfigureWebHost(web => web.UseTestServer()).Build();
        await host.StartAsync();
        return host;
    }

    [Theory]
    [InlineData("/status")]
    [InlineData("/beat_saber_multiplayer_status?service_environment=Production")]
    public async Task StatusRoutesAdvertise1470(string route)
    {
        using var host = await StartHost();
        var response = await host.GetTestClient().GetAsync(route);
        response.EnsureSuccessStatusCode();
        var body = JObject.Parse(await response.Content.ReadAsStringAsync());
        Assert.Equal("1.47.0", (string?)body["minimum_app_version"]);
    }
}
